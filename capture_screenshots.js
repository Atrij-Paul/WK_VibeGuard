const { chromium } = require('playwright');
const path = require('path');

const SCREENSHOTS_DIR = path.join(__dirname, 'screenshots');
const TEST_FILE = path.join(__dirname, 'Test', 'mixed_risk.tf');

(async () => {
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage({ viewport: { width: 1400, height: 900 } });

  // 1. Landing Page
  console.log('Capturing landing page...');
  await page.goto('http://localhost:3000', { waitUntil: 'networkidle', timeout: 15000 });
  await page.waitForTimeout(2000);
  await page.screenshot({ path: path.join(SCREENSHOTS_DIR, '01_landing_hero.png'), fullPage: false });

  // Scroll down for features
  await page.evaluate(() => window.scrollBy(0, 800));
  await page.waitForTimeout(1000);
  await page.screenshot({ path: path.join(SCREENSHOTS_DIR, '02_landing_features.png'), fullPage: false });

  // 2. Dashboard Upload
  console.log('Capturing dashboard upload...');
  await page.goto('http://localhost:3000/dashboard', { waitUntil: 'networkidle', timeout: 15000 });
  await page.waitForTimeout(1500);
  await page.screenshot({ path: path.join(SCREENSHOTS_DIR, '03_upload_area.png'), fullPage: false });

  // 3. Upload mixed_risk.tf
  console.log('Uploading mixed_risk.tf...');
  const fileInput = await page.$('input[type="file"]');
  if (fileInput) {
    await fileInput.setInputFiles(TEST_FILE);
    await page.waitForTimeout(8000); // Wait for analysis to complete
  }

  // 4. Overview Tab
  console.log('Capturing overview tab...');
  await page.screenshot({ path: path.join(SCREENSHOTS_DIR, '04_overview_dashboard.png'), fullPage: false });

  // Scroll to see AI summary and compliance
  await page.evaluate(() => window.scrollBy(0, 500));
  await page.waitForTimeout(500);
  await page.screenshot({ path: path.join(SCREENSHOTS_DIR, '05_overview_ai_summary.png'), fullPage: false });

  // 5. Findings Tab
  console.log('Capturing findings tab...');
  const findingsTab = await page.$('button:has-text("Findings")');
  if (findingsTab) {
    await findingsTab.click();
    await page.waitForTimeout(1000);
    await page.evaluate(() => window.scrollTo(0, 0));
    await page.screenshot({ path: path.join(SCREENSHOTS_DIR, '06_findings_tab.png'), fullPage: false });

    // Expand first finding
    const firstFinding = await page.$('.rounded-xl.border button');
    if (firstFinding) {
      await firstFinding.click();
      await page.waitForTimeout(500);
      await page.screenshot({ path: path.join(SCREENSHOTS_DIR, '07_finding_expanded.png'), fullPage: false });
    }
  }

  // 6. Attack Chains Tab
  console.log('Capturing attack chains tab...');
  const chainsTab = await page.$('button:has-text("Attack Chains")');
  if (chainsTab) {
    await chainsTab.click();
    await page.waitForTimeout(1000);
    await page.evaluate(() => window.scrollTo(0, 0));
    await page.screenshot({ path: path.join(SCREENSHOTS_DIR, '08_attack_chains.png'), fullPage: false });
  }

  // 7. Compliance Tab
  console.log('Capturing compliance tab...');
  const complianceTab = await page.$('button:has-text("Compliance")');
  if (complianceTab) {
    await complianceTab.click();
    await page.waitForTimeout(1000);
    await page.evaluate(() => window.scrollTo(0, 0));
    await page.screenshot({ path: path.join(SCREENSHOTS_DIR, '09_compliance_tab.png'), fullPage: false });

    await page.evaluate(() => window.scrollBy(0, 400));
    await page.waitForTimeout(500);
    await page.screenshot({ path: path.join(SCREENSHOTS_DIR, '10_compliance_violations.png'), fullPage: false });
  }

  // 8. Posture Tab
  console.log('Capturing posture tab...');
  const postureTab = await page.$('button:has-text("Posture")');
  if (postureTab) {
    await postureTab.click();
    await page.waitForTimeout(1000);
    await page.evaluate(() => window.scrollTo(0, 0));
    await page.screenshot({ path: path.join(SCREENSHOTS_DIR, '11_posture_gauges.png'), fullPage: false });

    await page.evaluate(() => window.scrollBy(0, 400));
    await page.waitForTimeout(500);
    await page.screenshot({ path: path.join(SCREENSHOTS_DIR, '12_posture_trajectory.png'), fullPage: false });
  }

  console.log('All screenshots captured!');
  await browser.close();
})();
