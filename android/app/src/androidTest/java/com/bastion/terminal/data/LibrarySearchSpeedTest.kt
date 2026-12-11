package com.bastion.terminal.data

import android.os.SystemClock
import android.util.Log
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import kotlinx.coroutines.runBlocking
import org.junit.Test
import org.junit.runner.RunWith

/**
 * Library search speed on the phone's own library. Read-only: it only searches (stats, search, retrieve) and never
 * imports, deletes or changes anything. Used to compare plain SQLite with SQLCipher (wipe-3, Claude 12-10): the same
 * test APK runs against the app installed before and after. Output: "SearchSpeed" log lines.
 */
@RunWith(AndroidJUnit4::class)
class LibrarySearchSpeedTest {
    private val queries = listOf(
        "water purification", "how much bleach per gallon", "hypothermia treatment", "radio frequency",
        "generator carbon monoxide", "bleeding first aid", "compass bearing", "battery storage temperature",
        "emergency shelter", "starting a fire", "snake bite", "boil water at high altitude",
    )

    @Test
    fun searchTimesOnTheOwnLibrary() = runBlocking<Unit> {
        val ctx = InstrumentationRegistry.getInstrumentation().targetContext
        val store = LibraryStore.get(ctx)
        var t = SystemClock.elapsedRealtimeNanos()
        val (docs, bytes) = store.stats()
        Log.i(TAG, "open+stats ms=${ms(t)} docs=$docs bytes=$bytes")
        for (q in queries) { store.search(q); store.retrieve(q) }   // warm-up
        val search = ArrayList<Double>()
        val retrieve = ArrayList<Double>()
        repeat(REPS) {
            for (q in queries) {
                t = SystemClock.elapsedRealtimeNanos(); store.search(q); search += ms(t)
                t = SystemClock.elapsedRealtimeNanos(); store.retrieve(q); retrieve += ms(t)
            }
        }
        Log.i(TAG, "search n=${search.size} median=${pct(search, 50)} p95=${pct(search, 95)} max=${search.max()}")
        Log.i(TAG, "retrieve n=${retrieve.size} median=${pct(retrieve, 50)} p95=${pct(retrieve, 95)} max=${retrieve.max()}")
    }

    private fun ms(start: Long) = (SystemClock.elapsedRealtimeNanos() - start) / 1e6

    private fun pct(xs: List<Double>, p: Int): Double = xs.sorted()[((xs.size - 1) * p) / 100]

    private companion object {
        const val TAG = "SearchSpeed"
        const val REPS = 5
    }
}
