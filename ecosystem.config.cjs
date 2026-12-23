// Gov's pm2 config. No secret goes into pm2 (q228): scripts/start-gov.sh
// reads .env at every start. Start it from a clean environment:
//   env -i HOME="$HOME" PATH="$PATH" USER="$USER" pm2 start ecosystem.config.cjs
module.exports = { apps: [{
  name: 'bosly-gov',
  script: '/home/bosly_accord/bosly-gov/scripts/start-gov.sh',
  interpreter: 'bash',
  cwd: '/home/bosly_accord/bosly-gov',
}]};
