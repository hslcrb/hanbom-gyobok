import { spawnSync } from 'node:child_process'
import { defineConfig } from 'vite'

// Workers Static Assets has a 25 MiB per-file limit. Leave the full scene in
// dist for local use and Pages. Only Wrangler omits it and follows _redirects.
export default defineConfig({
  // Skip the self-contained offline viewer when Vite discovers dependencies.
  optimizeDeps: { entries: ['index.html'] },
  plugins: [
    {
      name: 'blender-download',
      apply: 'build',
      generateBundle(_, bundle) {
        const scene = Object.keys(bundle).find((f) =>
          /^assets\/Hanbom-.*\.blend$/.test(f),
        )
        if (!scene) this.error('Missing Blender project')
        const revision =
          process.env.WORKERS_CI_COMMIT_SHA ||
          spawnSync('git', ['rev-parse', 'HEAD'], { encoding: 'utf8' }).stdout?.trim()
        if (!revision) {
          this.warn('No Git revision available. Keeping local Blender download only.')
          return
        }
        if (!/^[0-9a-f]{40}$/.test(revision)) this.error('Invalid source revision')
        this.emitFile({
          type: 'asset',
          fileName: '.assetsignore',
          source: '/' + scene + '\n',
        })
        this.emitFile({
          type: 'asset',
          fileName: '_redirects',
          source: `/${scene} https://raw.githubusercontent.com/hslcrb/hanbom-gyobok/${revision}/Hanbom.blend 302\n`,
        })
      },
    },
  ],
})
