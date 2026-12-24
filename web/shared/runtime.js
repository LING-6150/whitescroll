// Static trials run the same editor and player without a model or API server.
export const demo=document.documentElement.hasAttribute('data-demo');
export const apiFetch=demo?(await import('../demo/demo-data.js')).demoFetch:(...args)=>window.fetch(...args);
