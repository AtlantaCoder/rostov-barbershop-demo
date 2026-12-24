import {defineConfig} from 'vite';
import {createHash} from 'node:crypto';
// Production-only to avoid granting local dev/HMR permissions to the published site.
const secureDocument={name:'north-protected-document',apply:'build',transformIndexHtml:{order:'post',handler(html){
  const data=[...html.matchAll(/<script\b[^>]*type=["']application\/ld\+json["'][^>]*>([\s\S]*?)<\/script>/gi)];
  const allow=data.map(m=>"'sha256-"+createHash('sha256').update(m[1]).digest('base64')+"'").join(' ');
  const csp=`default-src 'none'; script-src 'self' ${allow}; style-src 'self'; img-src 'self' blob: data:; connect-src 'self' blob:; font-src 'self'; form-action 'none'; base-uri 'none'; object-src 'none'`;
  return html.replace(/(<meta charset=["']utf-8["']\s*\/?>)/i, '$1\n'+`<meta http-equiv="Content-Security-Policy" content="${csp}"><meta name="referrer" content="no-referrer">`);
}}};
export default defineConfig({plugins:[secureDocument],base:'./',build:{target:'es2022',assetsDir:'build',rollupOptions:{output:{manualChunks(id){if(id.includes('/three/'))return 'chair-engine';return undefined}}}},server:{host:'127.0.0.1'}});
