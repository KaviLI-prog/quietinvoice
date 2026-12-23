// QuietInvoice x AnomaPay: the credential-free layer, for real.
// Verifies against the published @anomaorg/anoma-app-sdk@2.0.1:
//   initSdk (WASM) -> createUserKeyring -> Pay Address encode/validate/decode.
// Settlement (mint/transfer/burn) additionally needs Heliax-issued backend,
// indexer and Envio credentials per docs.anoma.net/build-simple-app - that
// step is intentionally NOT faked here. No keys leave this process; the
// keyring generated below is a throwaway demo keyring, never persisted.
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

// Node note (verified 2026-12-23): initSdk() loads the WASM via fetch() on a
// file:// URL, which Node's fetch cannot do. Polyfill file: fetches in Node;
// browsers need no polyfill.
const origFetch = globalThis.fetch;
globalThis.fetch = async (input, init) => {
  const url = typeof input === "string" ? input : input?.url ?? String(input);
  if (url.startsWith("file:")) {
    return new Response(readFileSync(fileURLToPath(url)),
      { headers: { "content-type": "application/wasm" } });
  }
  return origFetch(input, init);
};

const sdk = await import("@anomaorg/anoma-app-sdk");
await sdk.initSdk();

const keyring = sdk.createUserKeyring();
const payAddress = sdk.getPayAddressFromKeyring(keyring);
const checks = [];
const assert = (name, cond) => { checks.push([name, !!cond]); if (!cond) process.exitCode = 1; };

assert("Pay Address generated", typeof payAddress === "string" && payAddress.length > 0);
assert(`Pay Address length is 184 chars (got ${payAddress.length}; docs say 180)`,
       payAddress.length === 184);
assert(`PAY_ADDRESS_BYTE_LENGTH is 135 (got ${sdk.PAY_ADDRESS_BYTE_LENGTH})`,
       sdk.PAY_ADDRESS_BYTE_LENGTH === 135);
assert("isValidPayAddress accepts own address", sdk.isValidPayAddress(payAddress));
assert("isValidPayAddress rejects tampered address",
       !sdk.isValidPayAddress(payAddress.slice(0, -2) + "AA"));
assert("isValidPayAddress rejects garbage", !sdk.isValidPayAddress("hello"));
const keys = sdk.decodePayAddress(payAddress);
assert("decode: authority 33B", keys.authorityPublicKey.length === 33);
assert("decode: discovery 33B", keys.discoveryPublicKey.length === 33);
assert("decode: encryption 33B", keys.encryptionPublicKey.length === 33);
assert("decode: nullifier commitment 32B", keys.nullifierKeyCommitment.length === 32);
assert("encode(extract(keyring)) round-trips",
       sdk.encodePayAddress(sdk.extractUserPublicKeys(keyring)) === payAddress);
// Documented-but-not-published surface (docs.anoma.net vs npm 2.0.1):
for (const name of ["initWasm", "TransferBackendClient", "IndexerClient",
                    "EnvioClient", "allSupportedChains"]) {
  console.log(`note: docs mention ${name}; published 2.0.1 exports it: ${name in sdk}`);
}
console.log(`note: published 2.0.1 exports initSdk: ${"initSdk" in sdk}, ` +
            `TransferBuilder: ${"TransferBuilder" in sdk}, ` +
            `ParametersDraftResolver: ${"ParametersDraftResolver" in sdk}, ` +
            `PayloadBuilder: ${"PayloadBuilder" in sdk}`);
for (const [name, ok] of checks) console.log(`${ok ? "PASS" : "FAIL"}  ${name}`);
console.log(`\nDemo Pay Address (throwaway, do not send funds):\n${payAddress}`);
console.log(`\n${checks.filter(c => c[1]).length}/${checks.length} SDK checks passed`);
