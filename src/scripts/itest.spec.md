# VS Code integration launcher

Parent: [Developer verification scripts](verification.md)
Source: [itest.js](itest.js)

## Responsibility

`scripts/itest.js` launches a real VS Code extension-host integration run in
an isolated profile and throwaway workspace. It prepares fixtures and process
arguments; assertions live in `test/integration/suite.ts` and `pairs.ts`.

## Contract

After compilation, invoke with optional `VSCODE_BIN`; the default is the
macOS Visual Studio Code executable. The script creates two source/spec pairs
and a root spec, configures a deliberately unknown Annotator provider, and
launches VS Code with extensions disabled except the development extension,
workspace trust disabled, and isolated user/extensions directories.

`--extensionTestsPath` points to compiled `suite.js`. Standard I/O is
inherited, `ELECTRON_RUN_AS_NODE` is cleared to avoid shell-environment
interference, and the child exit status becomes the script status.

## Invariants

Tests execute inside Electron/Node with real VS Code APIs, not mocks.
Fixtures are temporary and outside the repository. The invalid provider is
intentional and must produce a clear pre-LLM configuration error. Cleanup
of the temporary parent directory is left to the operating system.

## Collaboration and verification

`npm run itest` compiles before launch. The suite checks activation,
secondary-sidebar containers, Pi ESM import, SQLite, command registration,
configuration failure, and native pair layout. Launcher changes require a
full desktop run; unit tests cannot verify this process boundary.
