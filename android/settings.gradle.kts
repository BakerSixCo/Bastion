pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
        // JitPack builds from GitHub on demand, so it serves exactly one group: usb-serial-for-android (the standard
        // Android USB serial library, published only there; owner 12-01 approved it). Gradle dependency verification
        // (gradle/verification-metadata.xml) pins its SHA-256 (gap plan 3.1 point 3).
        exclusiveContent {
            forRepository { maven("https://jitpack.io") { name = "JitPack" } }
            filter { includeGroup("com.github.mik3y") }
        }
    }
}
rootProject.name = "bastion"
include(":app")
