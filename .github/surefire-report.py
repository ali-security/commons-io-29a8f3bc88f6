"""Print a per-test skip report and totals from the Surefire XML reports.

Surefire's console output gives only a per-class skip count; this names every
skipped test with the reason JUnit recorded (an @Disabled annotation or a
failed assumption), so the end of the CI log carries the full result summary.
"""
import glob
import xml.etree.ElementTree as ET

totals = {"tests": 0, "failures": 0, "errors": 0, "skipped": 0}
skips = []
for path in sorted(glob.glob("target/surefire-reports/TEST-*.xml")):
    root = ET.parse(path).getroot()
    for key in totals:
        totals[key] += int(root.get(key, "0"))
    for case in root.iter("testcase"):
        skipped = case.find("skipped")
        if skipped is None:
            continue
        reason = (skipped.get("message") or skipped.text or "").strip()
        reason = reason.splitlines()[0][:200] if reason else "skipped by the test source (no message recorded)"
        skips.append("SKIPPED %s#%s -- reason: %s" % (case.get("classname"), case.get("name"), reason))

print("==== Surefire skip report ====")
for line in skips:
    print(line)
print(
    "==== Surefire totals: tests run: %d, passed: %d, failures: %d, errors: %d, skipped: %d ===="
    % (
        totals["tests"],
        totals["tests"] - totals["failures"] - totals["errors"] - totals["skipped"],
        totals["failures"],
        totals["errors"],
        totals["skipped"],
    )
)
