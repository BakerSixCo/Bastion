import com.tom_roush.pdfbox.pdmodel.PDDocument;
import com.tom_roush.pdfbox.pdmodel.PDPage;
import com.tom_roush.pdfbox.text.PDFTextStripper;

import java.io.BufferedOutputStream;
import java.io.BufferedWriter;
import java.io.DataOutputStream;
import java.io.IOException;
import java.io.StringWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;

public final class KitPdfText {
    private static final class PageStripper extends PDFTextStripper {
        private final StringWriter text = new StringWriter();
        private final List<String> pages;
        private int pageStart;
        private final long[] pageNanos;

        PageStripper(int pageCount, boolean sortByPosition, boolean timing) throws IOException {
            // LibraryStore.kt uses these settings for the entire document.
            setSortByPosition(sortByPosition);
            setParagraphEnd("\n\n");
            setPageEnd("\n\n");
            pages = new ArrayList<>(Collections.nCopies(pageCount, ""));
            pageNanos = timing ? new long[pageCount] : null;
            if (pageNanos != null) Arrays.fill(pageNanos, -1);
        }

        @Override
        public void processPage(PDPage page) throws IOException {
            if (pageNanos == null) {
                super.processPage(page);
                return;
            }
            int index = getCurrentPageNo() - 1;
            long start = System.nanoTime();
            super.processPage(page);
            pageNanos[index] = System.nanoTime() - start;
        }

        @Override
        protected void startPage(PDPage page) {
            pageStart = text.getBuffer().length();
        }

        @Override
        protected void endPage(PDPage page) {
            pages.set(getCurrentPageNo() - 1, text.getBuffer().substring(pageStart));
        }

        List<String> extract(PDDocument document) throws IOException {
            writeText(document, text);
            // Empty physical pages are retained. Check that no stripper output
            // fell outside the page boundaries before normalizing each page.
            if (!String.join("", pages).equals(text.toString())) {
                throw new IOException("Page slices do not reproduce the full stripper output");
            }
            return pages;
        }
    }

    private static void stagePages(Path destination, List<String> pages) throws IOException {
        // Length prefixes preserve empty pages and any literal text-layer controls.
        try (DataOutputStream output = new DataOutputStream(
                new BufferedOutputStream(Files.newOutputStream(destination)))) {
            for (String page : pages) {
                byte[] bytes = page.getBytes(StandardCharsets.UTF_8);
                output.writeInt(bytes.length);
                output.write(bytes);
            }
        }
    }

    private static void extract(Path input, Path output, boolean sortByPosition,
                                BufferedWriter documents, BufferedWriter pageTimes) throws IOException {
        long start = System.nanoTime();
        byte[] bytes = Files.readAllBytes(input);
        long loaded = System.nanoTime();
        try (PDDocument document = PDDocument.load(bytes)) {
            long opened = System.nanoTime();
            PageStripper stripper = new PageStripper(document.getNumberOfPages(), sortByPosition, documents != null);
            List<String> pages = stripper.extract(document);
            long stripped = System.nanoTime();
            // The phone checks this threshold against the raw string with Kotlin Char semantics.
            long lettersOrDigits = pages.stream()
                .mapToLong(page -> page.chars().filter(Character::isLetterOrDigit).count()).sum();
            boolean acceptedByAppGate = lettersOrDigits >= Math.max(20, bytes.length / 2000);
            stagePages(output.resolve(input.getFileName() + ".pages"), pages);
            if (documents != null) {
                long staged = System.nanoTime();
                String name = input.getFileName().toString();
                documents.write(name + "\t" + bytes.length + "\t" + pages.size() + "\t"
                    + (loaded - start) + "\t" + (opened - loaded) + "\t" + (stripped - opened)
                    + "\t" + (staged - stripped) + "\t" + acceptedByAppGate);
                documents.newLine();
                for (int index = 0; index < pages.size(); index++) {
                    long elapsed = stripper.pageNanos[index];
                    pageTimes.write(name + "\t" + (index + 1) + "\t"
                        + (elapsed < 0 ? "" : Long.toString(elapsed)));
                    pageTimes.newLine();
                }
            }
            System.out.printf("OK %s (%d pages, text-layer gate %s)%n",
                input.getFileName(), pages.size(), acceptedByAppGate ? "pass" : "reject");
        }
    }

    public static void main(String[] args) throws IOException {
        Path output = Files.createDirectories(Path.of(args[0]));
        boolean sortByPosition = Boolean.parseBoolean(args[2]);
        boolean timing = args.length > 3;
        int failures = 0;
        try (BufferedWriter documents = timing ? Files.newBufferedWriter(output.resolve("document-times.tsv")) : null;
             BufferedWriter pages = timing ? Files.newBufferedWriter(output.resolve("page-times.tsv")) : null) {
            if (timing) {
                documents.write("source\tbytes\tpages\tread_ns\topen_ns\tstrip_ns\tgate_and_stage_ns\tgate_pass\n");
                pages.write("source\tpage\tstrip_page_ns\n");
            }
            for (String path : Files.readAllLines(Path.of(args[1]))) {
                Path input = Path.of(path);
                try {
                    extract(input, output, sortByPosition, documents, pages);
                } catch (IOException | RuntimeException | LinkageError error) {
                    failures++;
                    System.err.println("FAILED " + input.getFileName());
                    error.printStackTrace(System.err);
                }
            }
        }
        if (failures > 0) System.exit(1);
    }
}
