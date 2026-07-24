#!/usr/bin/env node
/**
 * Colab T4 Setup — uploads notebook, sets GPU, runs all, generates share link
 * Uses existing Chrome profile (already logged into dadkaunghtut@gmail.com)
 */
import { chromium } from 'playwright';
import path from 'path';
import { fileURLToPath } from 'url';
import fs from 'fs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const NOTEBOOK = '/Users/kaung/.openclaw-autoclaw/workspace/free-vps-rdp/colab/T4_GPU_Daily_Compute.ipynb';
const PROFILE = '/Users/kaung/Library/Application Support/Google/Chrome';
const SCREENSHOT = '/Users/kaung/.openclaw-autoclaw/workspace/.openclaw/tmp';
const EMAIL = 'dadkaunghtut@gmail.com';

const sleep = ms => new Promise(r => setTimeout(r, ms));
const log = (...a) => console.log(new Date().toLocaleTimeString(), ...a);
const now = () => new Date().toISOString().replace(/[:.]/g, '-');

log('🚀 Colab T4 Setup');

// Kill Chrome first so we can launch with persistent context
try { process.kill(parseInt(require('child_process').execSync("pgrep -f 'Google Chrome' | head -1").toString().trim())); } catch {}
await sleep(3000);

// Launch with real profile
log('📡 Launching Chrome with real profile...');
const ctx = await chromium.launchPersistentContext(PROFILE, {
  headless: false,
  channel: 'chrome',
  viewport: { width: 1280, height: 900 },
  args: [
    '--disable-blink-features=AutomationControlled',
    '--no-first-run',
    '--no-default-browser-check',
    '--disable-features=IsolateOrigins,site-per-process',
  ],
});

const page = ctx.pages()[0] || await ctx.newPage();
// Anti-detection
await page.addInitScript(() => {
  delete Object.getPrototypeOf(navigator).webdriver;
  Object.defineProperty(navigator, 'plugins', { get: () => [1,2,3,4,5] });
});

try {
  // Step 1: Open Colab
  log('📡 Opening Colab...');
  await page.goto('https://colab.research.google.com/', { waitUntil: 'domcontentloaded', timeout: 30000 });
  await sleep(5000);
  log('📄 Page:', await page.title());

  // Step 2: Sign in if needed
  const signInLink = page.locator('a:has-text("Sign in")');
  const needSignIn = await signInLink.isVisible({ timeout: 3000 }).catch(() => false);

  if (needSignIn) {
    log('🔑 Signing in...');
    await signInLink.click();
    await sleep(5000);

    // Check for Google account picker (already logged into Chrome)
    const accountPicker = page.locator(`[data-identifier="${EMAIL}"]`);
    if (await accountPicker.isVisible({ timeout: 3000 }).catch(() => false)) {
      log('   Account found, clicking...');
      await accountPicker.click();
      await sleep(3000);

      // Check if password is needed
      const pwBox = page.locator('input[type="password"]');
      if (await pwBox.isVisible({ timeout: 3000 }).catch(() => false)) {
        log('🔐 Password required — please type in the browser window');
        log('   Waiting 120s...');
        try { await page.waitForURL('**/colab.research.google.com/**', { timeout: 120000 }); } catch { log('   Timeout'); }
      }
    } else {
      // New email input
      const emailBox = page.locator('input[type="email"]');
      if (await emailBox.isVisible({ timeout: 3000 }).catch(() => false)) {
        await emailBox.fill(EMAIL);
        await sleep(300);
        await page.locator('button:has-text("Next")').click();
        await sleep(4000);

        const pwBox2 = page.locator('input[type="password"]');
        if (await pwBox2.isVisible({ timeout: 3000 }).catch(() => false)) {
          log('🔐 Password required — please type in the browser window');
          log('   Waiting 120s...');
          try { await page.waitForURL('**/colab.research.google.com/**', { timeout: 120000 }); } catch {}
        }
      }
    }
    await sleep(3000);
  }

  // Check if we got to the notebook
  log('✅ Current URL:', page.url());
  log('📄 Title:', await page.title());

  // Check if we're on a notebook page
  const colabNotebook = page.locator('colab-notebook');
  const onNotebook = await colabNotebook.isVisible({ timeout: 3000 }).catch(() => false);

  if (!onNotebook) {
    log('📝 Opening new notebook...');
    await page.goto('https://colab.research.google.com/#create=true', { waitUntil: 'domcontentloaded', timeout: 30000 });
    await sleep(5000);
    log('   New page:', await page.title());
  }

  // Step 3: Upload notebook via File menu
  log('📤 Uploading notebook...');
  
  // Click File menu button
  const fileMenuBtn = page.locator('#file-menu-button');
  if (await fileMenuBtn.isVisible({ timeout: 3000 }).catch(() => false)) {
    await fileMenuBtn.click();
    await sleep(1000);
  }

  // Click "Upload notebook" option
  const uploadLink = page.locator('text=Upload notebook').first();
  if (await uploadLink.isVisible({ timeout: 3000 }).catch(() => false)) {
    await uploadLink.click();
    await sleep(2000);

    // Wait for file chooser and set the file
    const [fileChooser] = await Promise.all([
      page.waitForEvent('filechooser', { timeout: 10000 }),
      sleep(1000),
    ]);
    await fileChooser.setFiles(NOTEBOOK);
    log('✅ Notebook uploaded');
    await sleep(5000);
  } else {
    log('⚠️ Could not find "Upload notebook" — trying Ctrl+O shortcut');
    await page.keyboard.press('Meta+o');
    await sleep(3000);
    const [fc] = await Promise.all([
      page.waitForEvent('filechooser', { timeout: 10000 }),
    ]);
    await fc.setFiles(NOTEBOOK);
    log('✅ Notebook uploaded via keyboard');
    await sleep(5000);
  }

  // Step 4: Set T4 GPU
  log('⚙️ Setting T4 GPU...');
  
  const runtimeBtn = page.locator('#runtime-menu-button');
  if (await runtimeBtn.isVisible({ timeout: 3000 }).catch(() => false)) {
    await runtimeBtn.click();
    await sleep(1000);
  }

  const changeRT = page.locator('text=Change runtime type').first();
  if (await changeRT.isVisible({ timeout: 3000 }).catch(() => false)) {
    await changeRT.click();
    await sleep(2000);

    // Select T4 GPU from hardware accelerator dropdown
    const hwDropdown = page.locator('select[title="Hardware accelerator"], #hardware-accelerator');

    if (await hwDropdown.isVisible({ timeout: 2000 }).catch(() => false)) {
      // Try T4 first, then any GPU
      try {
        await hwDropdown.selectOption('T4 GPU');
        log('   T4 GPU ✓');
      } catch {
        try {
          await hwDropdown.selectOption('GPU');
          log('   GPU (general) ✓');
        } catch {
          log('   ⚠️ Could not select GPU from dropdown');
        }
      }
    }

    // Click Save
    const saveBtn = page.locator('button:has-text("Save"), button:has-text("save")').first();
    if (await saveBtn.isVisible({ timeout: 2000 }).catch(() => false)) {
      await saveBtn.click();
      await sleep(3000);
    }
  } else {
    log('   ⚠️ Change runtime not found');
  }

  // Step 5: Connect to runtime
  log('🔌 Connecting to runtime...');
  const connectBtn = page.locator('button:has-text("Connect"), colab-connect-button');
  if (await connectBtn.isVisible({ timeout: 3000 }).catch(() => false)) {
    await connectBtn.first().click();
    log('   Connecting...');
    await sleep(15000); // Wait for runtime to initialize
  }

  // Step 6: Run all cells
  log('▶️ Running all cells...');
  
  const runtimeBtn2 = page.locator('#runtime-menu-button');
  if (await runtimeBtn2.isVisible({ timeout: 3000 }).catch(() => false)) {
    await runtimeBtn2.click();
    await sleep(800);
  }

  const runAll = page.locator('text=Run all').first();
  if (await runAll.isVisible({ timeout: 3000 }).catch(() => false)) {
    await runAll.click();
    log('   Running...');
    await sleep(5000);
  } else {
    // Try Ctrl+F9
    await page.keyboard.press('Control+f9');
    log('   Ctrl+F9 sent');
    await sleep(5000);
  }

  // Step 7: Monitor execution
  log('⏳ Monitoring execution (max 15 min)...');
  let cellsDone = false;
  for (let i = 0; i < 30 && !cellsDone; i++) {
    await sleep(30000);
    const stopBtns = await page.locator('[title="Stop execution"], colab-run-button[executing]').count();
    if (stopBtns === 0) {
      log(`✅ All cells complete! (${(i + 1) * 30}s)`);
      cellsDone = true;
    } else {
      log(`⏳ ${(i + 1) * 30}s — ${stopBtns} cells running`);
    }
  }

  // Step 8: Screenshot results
  const ssPath = `${SCREENSHOT}/colab-t4-result.png`;
  await page.screenshot({ path: ssPath, fullPage: true });
  log('📸 Screenshot:', ssPath);

  // Step 9: Generate share link
  log('📎 Generating share link...');
  
  // Click Share button
  const shareBtn = page.locator('button:has-text("Share"), [aria-label="Share notebook"]').first();
  if (await shareBtn.isVisible({ timeout: 3000 }).catch(() => false)) {
    await shareBtn.click();
    await sleep(3000);
  }

  // Click "Change" for permissions
  const changePerm = page.locator('text=Change, text=change').first();
  if (await changePerm.isVisible({ timeout: 3000 }).catch(() => false)) {
    await changePerm.click();
    await sleep(2000);

    // Select "Anyone with the link"
    const anyoneLink = page.locator('text=Anyone with the link').first();
    if (await anyoneLink.isVisible({ timeout: 2000 }).catch(() => false)) {
      await anyoneLink.click();
      await sleep(1000);
      // Save/Done
      const doneBtn = page.locator('button:has-text("Done"), button:has-text("Save")').first();
      if (await doneBtn.isVisible({ timeout: 2000 }).catch(() => false)) {
        await doneBtn.click();
        await sleep(2000);
      }
    }
  }

  // Copy link
  const copyLinkBtn = page.locator('button:has-text("Copy link"), [aria-label="Copy link"]').first();
  if (await copyLinkBtn.isVisible({ timeout: 3000 }).catch(() => false)) {
    await copyLinkBtn.click();
    log('📎 Link copied to clipboard');
  }

  // Get the link from the share dialog
  const linkInput = page.locator('input[type="text"], [aria-label="Shareable link"]').first();
  let sharedUrl = '';
  if (await linkInput.isVisible({ timeout: 2000 }).catch(() => false)) {
    sharedUrl = await linkInput.inputValue();
    log('🔗 Share URL:', sharedUrl);
  }

  // Step 10: Save to Drive (File → Save a Copy in Drive)
  log('💾 Saving copy to Drive...');
  const fileMenu = page.locator('#file-menu-button');
  if (await fileMenu.isVisible({ timeout: 3000 }).catch(() => false)) {
    await fileMenu.click();
    await sleep(1000);
  }
  const saveCopy = page.locator('text=Save a copy in Drive').first();
  if (await saveCopy.isVisible({ timeout: 3000 }).catch(() => false)) {
    await saveCopy.click();
    log('   Saved to Drive');
    await sleep(5000);
  }

  // Final screenshot
  await page.screenshot({ path: `${SCREENSHOT}/colab-t4-final.png`, fullPage: true });
  log('📸 Final screenshot saved');

  // Save URL to file
  if (sharedUrl) {
    fs.writeFileSync(`${__dirname}/../T4_NOTEBOOK_URL.txt`, sharedUrl);
    log('📝 URL saved to T4_NOTEBOOK_URL.txt');
  }

  log('✅ ALL DONE!');
  log('   Share URL:', sharedUrl || 'Not captured — check T4_NOTEBOOK_URL.txt');
  log('   Screenshots:', `${SCREENSHOT}/colab-t4-*.png`);
  log('   Browser stays open — close manually or Ctrl+C');

  // Keep alive
  await new Promise(() => {});

} catch (err) {
  log('❌ Error:', err.message);
  console.error(err.stack);
  await page.screenshot({ path: `${SCREENSHOT}/colab-t4-error.png`, fullPage: true }).catch(() => {});
  log('📸 Error screenshot saved');
}
