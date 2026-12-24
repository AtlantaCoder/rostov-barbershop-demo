import {defineConfig,devices} from '@playwright/test';
const customChromium=process.env.QA_CHROMIUM;
export default defineConfig({
 testDir:'./tests',testMatch:'**/*.spec.mjs',timeout:120000,expect:{timeout:20000},workers:1,
 use:{baseURL:'http://127.0.0.1:4173/',locale:'ru-RU',timezoneId:'Europe/Moscow',reducedMotion:'reduce'},
 projects:[
  {name:'chromium',use:{...devices['Desktop Chrome'],...(customChromium?{launchOptions:{executablePath:customChromium,args:['--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader']}}:{})}},
  {name:'firefox',use:{...devices['Desktop Firefox'],...(process.env.QA_FIREFOX?{launchOptions:{executablePath:process.env.QA_FIREFOX}}:{})}},
  {name:'webkit',use:{...devices['Desktop Safari'],...(process.env.QA_WEBKIT?{launchOptions:{executablePath:process.env.QA_WEBKIT}}:{})}},
 ],webServer:{command:'npm run preview -- --port 4173 --strictPort',url:'http://127.0.0.1:4173/',reuseExistingServer:!process.env.CI,timeout:120000}
});
