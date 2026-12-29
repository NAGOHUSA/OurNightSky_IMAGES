// Builds the phone page for live.ournightsky.us/play (GitHub Pages repo NAGOHUSA/ONSLIVE) from the Worker's PAGE.
// The page is the same, but it calls the Worker's API by full URL, so viewers only ever see live.ournightsky.us.
// usage: node make_site_page.js /path/to/onslive/play/index.html
const fs=require('fs'),path=require('path');
const API='https://ons-play.round-surf-f7de.workers.dev';
const src=fs.readFileSync(path.join(__dirname,'worker.src.js'),'utf8');
const i=src.indexOf('const PAGE = `'),j=src.indexOf('`;',i);
let page=eval('`'+src.slice(i+'const PAGE = `'.length,j)+'`');
const rep=(a,b)=>{if(!page.includes(a))throw new Error('missing: '+a);page=page.split(a).join(b)};
rep("fetch(p,","fetch(API+p,");rep("fetch('/api/hello')","fetch(API+'/api/hello')");rep("fetch('/api/sky')","fetch(API+'/api/sky')");rep("fetch('/api/round')","fetch(API+'/api/round')");rep("fetch('/api/samboard')","fetch(API+'/api/samboard')");
{let sv=fs.readFileSync(path.join(__dirname,'..','chars','sam.svg'),'utf8').replace(/id="([^"]+)"/g,'id="m_$1"').replace(/url\(#([^)]+)\)/g,'url(#m_$1)').replace(/ width="\d+" height="\d+"/,'');rep('__SAM_MINI__',sv)}
rep("<script>","<script>\nconst API='"+API+"';");
fs.mkdirSync(path.dirname(process.argv[2]),{recursive:true});fs.writeFileSync(process.argv[2],page);console.log('ok',page.length);
