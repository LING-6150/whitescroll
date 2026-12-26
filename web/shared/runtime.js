// Static trials run the same editor and player without a model or API server.
export const demo=document.documentElement.hasAttribute('data-demo');
const offline=demo?await import('../demo/demo-data.js'):null;
export const apiFetch=offline?.demoFetch??((...args)=>window.fetch(...args));
export const examples=offline?.examples??[];
export const readingOptions=offline?.readingOptions;
