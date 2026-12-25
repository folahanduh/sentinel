/* Runs the connector on this computer, to try it out: node relay/server.js   then http://localhost:8140 */
require('http').createServer(require('./api/mcp.js')).listen(process.env.PORT||8140,()=>console.log('Sentinel prices on http://localhost:'+(process.env.PORT||8140)));
