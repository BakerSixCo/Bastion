import java.util.Properties

plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.android)
    alias(libs.plugins.kotlin.compose)
}

abstract class BundleKitManifest : DefaultTask() {
    @get:InputFile
    @get:PathSensitive(PathSensitivity.NONE)
    abstract val manifest: RegularFileProperty

    @get:OutputDirectory
    abstract val assets: DirectoryProperty

    @TaskAction
    fun bundle() {
        manifest.get().asFile.copyTo(assets.file("kit-manifest.json").get().asFile, overwrite = true)
    }
}

androidComponents.onVariants { variant ->
    val bundle = tasks.register<BundleKitManifest>("bundle${variant.name.replaceFirstChar { it.uppercaseChar() }}KitManifest") {
        manifest.set(rootProject.layout.projectDirectory.file("../tools/kit-manifest.json"))
        assets.set(layout.buildDirectory.dir("generated/kit-manifest/${variant.name}"))
    }
    variant.sources.assets?.addGeneratedSourceDirectory(bundle, BundleKitManifest::assets)
}

/** Minutes since 1970 of HEAD's commit (versionCode), or 1 when git is not available. */
val commitMinutes: Int = runCatching {
    providers.exec { commandLine("git", "log", "-1", "--format=%ct") }.standardOutput.asText.get().trim().toLong().div(60).toInt()
}.getOrDefault(1)

android {
    // -PunitTestHeap=256m runs the JVM tests in a phone-size heap (StatePackRouteTest memory checks).
    testOptions.unitTests.all { t -> (project.findProperty("unitTestHeap") as String?)?.let { t.maxHeapSize = it } }
    namespace = "com.bastion.terminal"
    compileSdk = 36

    // Release signing key (owner 2026-11-30): never in git. Absent key -> unsigned release APK.
    val keystoreFile = (project.findProperty("bastion.keystore") as String?)?.let(::file)
        ?: file("${System.getProperty("user.home")}/.bastion/keystore.properties")
    if (keystoreFile.isFile) {
        val keys = Properties().apply { keystoreFile.inputStream().use(::load) }
        signingConfigs.create("release") {
            storeFile = file(keys.getProperty("storeFile"))
            storePassword = keys.getProperty("storePassword")
            keyAlias = keys.getProperty("keyAlias")
            keyPassword = keys.getProperty("keyPassword")
            storeType = "pkcs12"
            enableV2Signing = true
            enableV3Signing = true // v3 allows key rotation later
        }
    } else {
        logger.warn("BASTION: no release key at $keystoreFile; release APKs will be unsigned.")
    }

    defaultConfig {
        applicationId = "com.bastion.terminal"
        minSdk = 29
        targetSdk = 35
        // Gap plan 5h: rises with every commit so an update always installs over an older build. Minutes since
        // 1970 of the commit being built: the same for every build of one commit, and it works in CI's shallow clone.
        // Without git it falls back to 1 (VersionCodeTest fails then, so a release is never built that way).
        versionCode = commitMinutes
        versionName = "0.1.0"
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }

    // One APK per ABI: phones get arm64-v8a only, the emulator x86_64 only (each ABI
    // carries ~70 MB of libkiwix + LiteRT-LM + PdfBox native code). Other ABIs are not built.
    splits {
        abi {
            isEnable = true
            reset()
            include("arm64-v8a", "x86_64")
            isUniversalApk = false
        }
    }

    buildTypes {
        release {
            // R8 shrinks the Java/Kotlin side (PdfBox + BouncyCastle are large); JNI-bound
            // libraries are kept whole in proguard-rules.pro.
            isMinifyEnabled = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
            // Release key (owner 2026-11-30, design audit): kept outside git in
            // ~/.bastion/keystore.properties (or -Pbastion.keystore=<file>). Without it the release APK is
            // left unsigned (fail-closed): it never falls back to the debug key.
            signingConfig = signingConfigs.findByName("release")
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    buildFeatures {
        compose = true
        // BuildConfig.DEBUG gates the guide's test-flow folder (guide/FlowStore): release builds never read it.
        buildConfig = true
    }
    // Lint gate (gap plan 5d): known issues are frozen in the baseline; any new warning or error fails the build.
    lint {
        baseline = file("lint-baseline.xml")
        warningsAsErrors = true
        abortOnError = true
        checkDependencies = false
        // "A newer version is available" checks ask the network and change with the date, so CI (online) and the PC
        // (offline) disagree (CI run 12-01). Versions are pinned on purpose and moved under the two-week rule.
        disable += setOf("GradleDependency", "NewerVersionAvailable", "AndroidGradlePluginVersion")
        // Timber (a MapLibre dependency, debug only) ships lint rules telling apps to log through Timber; BASTION uses
        // android.util.Log on purpose (no new logging library) and keeps its own no-message-text logging rule.
        disable += setOf("LogNotTimber", "StringFormatInTimber", "ThrowableNotAtBeginning", "BinaryOperationInTimber",
            "TimberArgCount", "TimberArgTypes", "TimberTagLength", "TimberExceptionLogging")
    }
    packaging {
        // Compress native libraries inside the APK (smaller sideload file; Android extracts
        // them at install).
        jniLibs { useLegacyPackaging = true }
    }
}

kotlin {
    compilerOptions {
        jvmTarget.set(org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17)
    }
}

dependencies {
    implementation(libs.androidx.core.ktx)
    implementation(libs.androidx.activity.compose)
    implementation(platform(libs.androidx.compose.bom))
    implementation(libs.androidx.compose.ui)
    implementation(libs.androidx.compose.foundation)
    implementation(libs.androidx.compose.material3)
    implementation(libs.androidx.compose.icons.core)
    implementation(libs.androidx.lifecycle.runtime.compose)
    implementation(libs.kotlinx.coroutines.android)
    implementation(libs.litertlm.android)
    implementation(libs.libkiwix)
    implementation(libs.pdfbox.android)
    // Mesh pod (gap plan 3): Meshtastic's official messages (JVM build, see the catalog) and the USB serial driver.
    implementation(libs.meshtastic.protobufs)
    implementation(libs.usb.serial)
    // Offline push-to-talk (owner 12-01): Vosk + JNA's Android build (the plain jar has no Android native library).
    implementation(libs.vosk.android) { exclude(group = "net.java.dev.jna") }
    implementation(libs.jna) { artifact { type = "aar" } }
    implementation(libs.sqlcipher.android)
    implementation(libs.tink.android)
    implementation(libs.androidx.sqlite)
    // MapLibre spike (gap plan 2): debug builds only, so release APKs are unchanged until the renderer gate passes.
    debugImplementation(libs.maplibre.android)
    debugImplementation(libs.okhttp) // MapLibre's own HTTP client, named only to switch it off (map/MapLibreHost)
    testImplementation(libs.junit)
    // Real org.json for JVM unit tests (the Android stub throws); test-only, not in the APK.
    testImplementation(libs.json)
    androidTestImplementation(libs.androidx.test.runner)
    androidTestImplementation(libs.androidx.test.ext.junit)
    // Compose UI tests on the device (Home, Apps, Settings). ui-test-manifest only adds the empty test activity to debug builds.
    androidTestImplementation(platform(libs.androidx.compose.bom))
    androidTestImplementation(libs.androidx.compose.ui.test.junit4)
    androidTestImplementation(libs.androidx.test.espresso.core)
    debugImplementation(libs.androidx.compose.ui.test.manifest)
}
