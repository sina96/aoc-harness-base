import java.io.File
import kotlin.system.exitProcess

// Inputs live in inputs/<year>/dayDD.txt and are gitignored (AoC asks people not to share them).

private fun root(): File {
    var dir: File? = File(System.getProperty("user.dir")).absoluteFile
    while (dir != null && !File(dir, "settings.gradle.kts").exists()) dir = dir.parentFile
    return dir ?: error("settings.gradle.kts not found above the working directory")
}

private fun inputFile(
    year: Int,
    day: Int,
    suffix: String = "",
) = File(root(), "inputs/$year/day%02d$suffix.txt".format(day))

fun tryInput(
    year: Int,
    day: Int,
): String? = inputFile(year, day).takeIf { it.exists() }?.readText()?.trimEnd('\n')

fun readInput(
    year: Int,
    day: Int,
): String =
    tryInput(year, day) ?: run {
        System.err.println("missing input: paste it into ${inputFile(year, day)}")
        exitProcess(1)
    }

/** Example n: 1 → dayDD.example.txt, 2 → dayDD.example2.txt (falls back to the first). */
fun readExample(
    year: Int,
    day: Int,
    n: Int = 1,
): String? =
    listOfNotNull(if (n > 1) ".example$n" else null, ".example")
        .map { inputFile(year, day, it) }
        .firstOrNull { it.exists() }
        ?.readText()
        ?.trimEnd('\n')
