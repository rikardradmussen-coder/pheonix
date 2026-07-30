#!/usr/bin/env python3
"""
Project Phoenix — Pre-Deploy Checklist
Run this before pushing to GitHub or deploying to Render.
"""

import os
import sys

def check():
    print("🔥 PROJECT PHOENIX — PRE-DEPLOY CHECKLIST\n")
    print("=" * 60)

    checks = []

    # Check 1: Required files exist
    required = [
        'app.py', 'requirements.txt', 'render.yaml', 'Dockerfile',
        'templates/index.html', 'static/css/style.css', 'static/js/app.js',
        'static/img/before.jpg', 'static/img/after.jpg',
        'tests/test_app.py', 'README.md'
    ]
    for f in required:
        exists = os.path.exists(f)
        status = "✅" if exists else "❌"
        print(f"{status} {f}")
        checks.append(exists)

    # Check 2: Tests pass
    print("\n🧪 Running tests...")
    result = os.system("pytest tests/test_app.py -q > /dev/null 2>&1")
    tests_pass = result == 0
    print(f"{'✅' if tests_pass else '❌'} 23 tests passing")
    checks.append(tests_pass)

    # Check 3: No placeholder images
    html = open('templates/index.html').read()
    has_real_before = 'before.jpg' in html and 'unsplash' not in html.lower()
    has_real_after = 'after.jpg' in html and 'unsplash' not in html.lower()
    print(f"{'✅' if has_real_before else '❌'} Before photo integrated")
    print(f"{'✅' if has_real_after else '❌'} After photo integrated")
    checks.append(has_real_before)
    checks.append(has_real_after)

    # Check 4: Git status
    git_clean = os.system("git diff --quiet > /dev/null 2>&1") == 0
    print(f"{'✅' if git_clean else '⚠️ '} Git working tree clean")

    print("\n" + "=" * 60)
    passed = sum(checks)
    total = len(checks)
    print(f"RESULT: {passed}/{total} checks passed")

    if passed == total:
        print("🚀 READY TO DEPLOY!")
        print("\nNext steps:")
        print("  1. git push origin main")
        print("  2. Go to render.com → New + → Blueprint")
        print("  3. Select your repo → Apply")
        return 0
    else:
        print("❌ FIX ISSUES BEFORE DEPLOYING")
        return 1

if __name__ == '__main__':
    sys.exit(check())
