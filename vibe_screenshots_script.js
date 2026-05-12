const { chromium } = require('playwright');
const path = require('path');

const OUTPUT_DIR = 'vibe_screenshots';
const TEST_FILE = path.resolve('Test/mixed_risk.tf');

(async () => {
    const browser = await chromium.launch({ headless: true });
    const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    const page = await context.newPage();

    console.log('--- Starting Screenshot Capture ---');

    // 1. Home
    console.log('Step 1: Homepage');
    await page.goto('http://localhost:3000');
    await page.waitForTimeout(2000);
    await page.screenshot({ path: `${OUTPUT_DIR}/01_homepage.png` });

    // 2. Dashboard Upload
    console.log('Step 2: Dashboard Upload');
    await page.goto('http://localhost:3000/dashboard');
    await page.waitForTimeout(2000);
    await page.screenshot({ path: `${OUTPUT_DIR}/02_dashboard_upload.png` });

    // 3. Upload and Results
    console.log('Step 3: Uploading mixed_risk.tf');
    const fileInput = await page.$('input[type="file"]');
    await fileInput.setInputFiles(TEST_FILE);
    
    console.log('Waiting for API results...');
    await page.waitForTimeout(10000); // Wait for scan + AI
    await page.screenshot({ path: `${OUTPUT_DIR}/03_overview_results.png` });

    // Scroll for AI Summary
    console.log('Step 4: AI Summary');
    await page.evaluate(() => window.scrollBy(0, 500));
    await page.waitForTimeout(1000);
    await page.screenshot({ path: `${OUTPUT_DIR}/04_ai_executive_summary.png` });

    // 4. Findings Tab
    console.log('Step 5: Findings Tab');
    await page.click('button:has-text("Findings")');
    await page.waitForTimeout(1000);
    await page.evaluate(() => window.scrollTo(0, 0));
    await page.screenshot({ path: `${OUTPUT_DIR}/05_findings_tab.png` });

    // Expand a finding
    console.log('Step 6: Expanded Finding');
    const firstFinding = await page.$('.rounded-xl.border button');
    if (firstFinding) {
        await firstFinding.click();
        await page.waitForTimeout(1000);
        await page.screenshot({ path: `${OUTPUT_DIR}/06_finding_details.png` });
    }

    // 5. Attack Chains
    console.log('Step 7: Attack Chains');
    await page.click('button:has-text("Attack Chains")');
    await page.waitForTimeout(1000);
    await page.screenshot({ path: `${OUTPUT_DIR}/07_attack_chains.png` });

    // 6. Compliance
    console.log('Step 8: Compliance');
    await page.click('button:has-text("Compliance")');
    await page.waitForTimeout(1000);
    await page.screenshot({ path: `${OUTPUT_DIR}/08_compliance_overview.png` });

    // 7. Posture
    console.log('Step 9: Posture');
    await page.click('button:has-text("Posture")');
    await page.waitForTimeout(1000);
    await page.screenshot({ path: `${OUTPUT_DIR}/09_posture_projections.png` });

    // Posture Trajectory
    console.log('Step 10: Posture Trajectory');
    await page.evaluate(() => window.scrollBy(0, 400));
    await page.waitForTimeout(1000);
    await page.screenshot({ path: `${OUTPUT_DIR}/10_posture_trend.png` });

    console.log('--- Finished Screenshot Capture ---');
    await browser.close();
})();
