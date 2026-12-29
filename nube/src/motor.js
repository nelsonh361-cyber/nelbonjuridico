// El reconocedor de letras. Cloudflare no deja compilar en marcha: se le entrega el módulo ya compilado.
import { createOCREngine } from 'tesseract-wasm';
import modulo from './ocr/tesseract-core.wasm';
import espanol from './ocr/spa.traineddata';

let listo = null;
export function motor() {
  listo ??= (async () => {
    const original = WebAssembly.instantiate;
    WebAssembly.instantiate = async (_, piezas) => ({ instance: await original.call(WebAssembly, modulo, piezas), module: modulo });
    try {
      const o = await createOCREngine({ wasmBinary: new ArrayBuffer(8) });
      o.loadModel(new Uint8Array(espanol));
      return o;
    } finally { WebAssembly.instantiate = original; }
  })().catch((e) => { listo = null; throw e; });
  return listo;
}
