// Exact identity for browser-local data. No normalization of text or numbers.
export async function digest(source){
  if(!globalThis.crypto?.subtle)return;
  const bytes=new TextEncoder().encode(source);
  const sum=await crypto.subtle.digest('SHA-256',bytes);
  return Array.from(new Uint8Array(sum),n=>n.toString(16).padStart(2,'0')).join('');
}
