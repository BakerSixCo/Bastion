package com.bastion.terminal.speech

import java.io.File

/**
 * Where the speech model lives: a managed asset like ZIMs and maps (CLAUDE.md), copied by the kit into
 * `Android/media/com.bastion.terminal/speech/<model folder>/`. BASTION never downloads it.
 */
object SpeechModels {
    const val FOLDER = "speech"

    /** A Vosk model folder has its acoustic model and its configuration. */
    fun isModelDir(dir: File): Boolean = File(dir, "am/final.mdl").isFile && File(dir, "conf/model.conf").isFile

    /** The first model found under each root's speech folder, phone storage before SD card, by folder name. */
    fun find(roots: List<File>): File? = roots.asSequence()
        .map { File(it, FOLDER) }
        .filter { it.isDirectory }
        .flatMap { it.listFiles().orEmpty().sortedBy { f -> f.name }.asSequence() }
        .firstOrNull { it.isDirectory && isModelDir(it) }
}
