// Send the old address (and www) to hakubacompass.com, keeping the path and query (301 = permanent, keeps search ranking).
// Runs only on page routes listed in /_routes.json, not on images or data files.
const CANONICAL = 'hakubacompass.com';
const OLD_HOSTS = ['hakuba-snow-compass.pages.dev', 'www.hakubacompass.com'];

export async function onRequest({ request, next }) {
  const url = new URL(request.url);
  if (OLD_HOSTS.includes(url.hostname)) {
    url.hostname = CANONICAL; url.protocol = 'https:'; url.port = '';
    return Response.redirect(url.toString(), 301);
  }
  return next();
}
