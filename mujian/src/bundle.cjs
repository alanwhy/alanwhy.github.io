const fs=require('fs'),esbuild=require('esbuild')
const js=esbuild.buildSync({entryPoints:['app.js'],bundle:true,write:false,format:'iife',minify:true,target:'es2020',legalComments:'inline'}).outputFiles[0].text
fs.writeFileSync('../viewer.js','/*'+fs.readFileSync('THREE-LICENSE.txt','utf8')+'*/\n'+js);
