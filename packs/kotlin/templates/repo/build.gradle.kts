plugins {
    kotlin("jvm") version "2.4.21"
    application
    id("org.jlleitschuh.gradle.ktlint") version "14.2.0"
}

repositories { mavenCentral() }

dependencies {
    testImplementation(kotlin("test"))
}

// JDK 25 is recommended; any JDK 17+ works. Gradle compiles with the JDK it runs on (JAVA_HOME, SDKMAN or jenv).
// To pin a JDK for this repo, set aoc.jdk=25 in gradle.properties: Gradle then finds that JDK among the installed ones.
kotlin {
    providers.gradleProperty("aoc.jdk").orNull?.let { jvmToolchain(it.toInt()) }
}

// Style feedback without breaking a mid-puzzle build: ./gradlew ktlintCheck / ktlintFormat
ktlint { ignoreFailures.set(true) }

application {
    // ./gradlew run -Pmain=y2026.Day07Kt
    mainClass.set(providers.gradleProperty("main").orElse("y2026.Day01Kt"))
}

tasks.named<JavaExec>("run") { workingDir = rootDir }

tasks.test {
    useJUnitPlatform()
    workingDir = rootDir
    testLogging { events("passed", "skipped", "failed") }
}
