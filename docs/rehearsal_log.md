# Clean-checkout rehearsal log

Appended by `scripts/rehearse_clean_checkout.py` (Requirement 24.6). Each entry records the commit rehearsed and the pass/fail result of every README step.

## 2026-11-27 17:43:44 UTC - FAIL

- Commit: `51b8f2c335674fbfa63350b051eda1a80170846d`
- Source: `C:\Users\ykuchana\Downloads\Suprt-proj\Suprt-pack\cloudserve-support-triage`
- Failing step: Step 2: Step 2. Install the dependencies (timed out after 1800s: pip install -r requirements.txt)

- Step 1: Step 1. Clone and create the virtual environment: **pass**
- Step 2: Step 2. Install the dependencies: **fail** (timed out after 1800s: pip install -r requirements.txt)
- Step 3: Step 3. Create the local `.env` file: **skipped**
- Step 4: Step 4. Start the API: **skipped**
- Step 5: Step 5. Run the evaluation harness: **skipped**
- Step 6: Step 6. Run the tests: **skipped**

## 2026-11-27 19:25:39 UTC - FAIL

- Commit: `51b8f2c335674fbfa63350b051eda1a80170846d`
- Source: `C:\Users\ykuchana\Downloads\Suprt-proj\Suprt-pack\cloudserve-support-triage`
- Failing step: Step 4: Step 4. Start the API (API exited early with status 1)

- Step 1: Step 1. Clone and create the virtual environment: **pass**
- Step 2: Step 2. Install the dependencies: **pass**
- Step 3: Step 3. Create the local `.env` file: **pass**
- Step 4: Step 4. Start the API: **fail** (API exited early with status 1)
- Step 5: Step 5. Run the evaluation harness: **skipped**
- Step 6: Step 6. Run the tests: **skipped**

## 2026-11-27 21:07:06 UTC - PASS

- Commit: `d30fca050ea11e4e49028945859e70613a41910b`
- Source: `C:\Users\ykuchana\Downloads\Suprt-proj\Suprt-pack\cloudserve-support-triage`

- Step 1: Step 1. Clone and create the virtual environment: **pass**
- Step 2: Step 2. Install the dependencies: **pass**
- Step 3: Step 3. Create the local `.env` file: **pass**
- Step 4: Step 4. Start the API: **pass**
- Step 5: Step 5. Run the evaluation harness: **pass**
- Step 6: Step 6. Run the tests: **pass**
