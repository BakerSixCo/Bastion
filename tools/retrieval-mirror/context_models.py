"""Offline semantic scoring for an already retrieved passage pool."""
from hashlib import file_digest
from pathlib import Path

import numpy as np
from tokenizers import Tokenizer


BGE_MODEL = "828e1496d7fabb79cfa4dcd84fa38625c0d3d21da474a00f08db0f559940cf35"
MINILM_MODEL = "5d3e70fd0c9ff14b9b5169a51e957b7a9c74897afd0a35ce4bd318150c1d4d4a"
MINILM_TOKENIZER = "d241a60d5e8f04cc1b2b3e9ef7a4921b27bf526d9f6050ab90f9267a1f9e5c66"
TYPES = {"tensor(int64)": np.int64, "tensor(int32)": np.int32}


def verify(path, expected):
    with path.open("rb") as stream:
        actual = file_digest(stream, "sha256").hexdigest()
    if actual != expected:
        raise ValueError(f"SHA-256 mismatch for {path}")


class OnnxScorer:
    def __init__(self, directory, architecture, threads=2, *, device="CPU"):
        root = Path(directory)
        self.cross_encoder = architecture == "minilm"
        if not self.cross_encoder and architecture != "bge":
            raise ValueError(f"Unknown architecture {architecture}")
        model = root / ("onnx/model.onnx" if self.cross_encoder else "model.onnx")
        verify(model, MINILM_MODEL if self.cross_encoder else BGE_MODEL)
        tokenizer = root / "tokenizer.json"
        if self.cross_encoder:
            verify(tokenizer, MINILM_TOKENIZER)
            self.tokenizer = Tokenizer.from_file(str(tokenizer))
            self.output = "logits"
        else:
            from tokenizers.models import WordPiece
            from tokenizers.normalizers import BertNormalizer
            from tokenizers.pre_tokenizers import BertPreTokenizer
            from tokenizers.processors import TemplateProcessing

            vocabulary = root / "vocab.txt"
            verify(vocabulary, "07eced375cec144d27c900241f3e339478dec958f92fddbc551f295c992038a3")
            self.tokenizer = Tokenizer(WordPiece.from_file(str(vocabulary), unk_token="[UNK]"))
            self.tokenizer.normalizer = BertNormalizer(
                clean_text=True, handle_chinese_chars=True, strip_accents=True, lowercase=True
            )
            self.tokenizer.pre_tokenizer = BertPreTokenizer()
            self.tokenizer.post_processor = TemplateProcessing(
                single="[CLS] $A [SEP]",
                special_tokens=[(token, self.tokenizer.token_to_id(token)) for token in ("[CLS]", "[SEP]")],
            )
            self.output = "last_hidden_state"
        self.tokenizer.enable_truncation(max_length=512, strategy="only_second" if self.cross_encoder else "longest_first")
        self.tokenizer.enable_padding(pad_id=self.tokenizer.token_to_id("[PAD]"), pad_token="[PAD]")
        # "NPU" or "OV:CPU" run through OpenVINO with a static [1, 512] shape; "CPU" uses onnxruntime.
        self.npu = device in ("NPU", "OV:CPU")
        if self.npu:
            from openvino import Core

            core = Core()
            graph = core.read_model(model)
            self.inputs = {port.get_any_name(): np.dtype(port.get_element_type().to_dtype())
                           for port in graph.inputs}
            graph.reshape({name: [1, 512] for name in self.inputs})
            self.tokenizer.enable_padding(length=512, pad_id=self.tokenizer.token_to_id("[PAD]"),
                                          pad_token="[PAD]")
            self.session = core.compile_model(graph, "CPU" if device == "OV:CPU" else device)
            self.npu_output = self.session.output(self.output)
        else:
            if device != "CPU":
                raise ValueError(f"Unknown device {device}")
            import onnxruntime as ort

            options = ort.SessionOptions()
            options.intra_op_num_threads = threads
            options.inter_op_num_threads = 1
            self.session = ort.InferenceSession(str(model), sess_options=options, providers=["CPUExecutionProvider"])
            self.inputs = {item.name: TYPES[item.type] for item in self.session.get_inputs()}
            if self.output not in {item.name for item in self.session.get_outputs()}:
                raise ValueError(f"Expected output {self.output}")

    def encode(self, entries):
        tokenized = self.tokenizer.encode_batch(entries)
        values = {
            "input_ids": [row.ids for row in tokenized],
            "attention_mask": [row.attention_mask for row in tokenized],
            "token_type_ids": [row.type_ids for row in tokenized],
        }
        feed = {name: np.asarray(values[name], dtype=dtype) for name, dtype in self.inputs.items()}
        if self.npu:
            return np.concatenate([self.session({name: value[i:i + 1] for name, value in feed.items()})[
                self.npu_output].copy() for i in range(len(entries))])
        result, = self.session.run([self.output], feed)
        return result

    def score(self, question, passages):
        if not passages:
            return []
        # The pinned MiniLM pair tokenizer reserves separator tokens. Reject an
        # overlength question even without its passage rather than truncating its intent.
        # Count real tokens only: the OpenVINO path pads every input to 512 (12-01: counting the padding marked
        # every question overlength, so the NPU job saved -inf for everything).
        if sum(self.tokenizer.encode(question, add_special_tokens=False).attention_mask) >= 509:
            return [float("-inf")] * len(passages)
        texts = [f"{passage.label}\n{passage.plain_text}" for passage in passages]
        if self.cross_encoder:
            values = [self.encode([(question, text) for text in texts[i:i + 8]]).reshape(-1)
                      for i in range(0, len(texts), 8)]
        else:
            q = self.encode([question])[0, 0]
            q /= np.linalg.norm(q)
            values = []
            for i in range(0, len(texts), 8):
                vectors = self.encode(texts[i:i + 8])[:, 0]
                vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
                values.append(vectors @ q)
        scores = np.concatenate(values)
        if not np.all(np.isfinite(scores)):
            raise ValueError("non-finite scores; refusing to save them")
        return scores.tolist()
