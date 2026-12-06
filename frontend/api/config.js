// Vercel serverless endpoint: the URL is public, never return any secrets.
module.exports = function handler(req, res) {
  if (req.method !== 'GET') {
    res.setHeader('Allow', 'GET');
    return res.status(405).json({error: 'Method not allowed'});
  }
  const raw = (process.env.MEMORYMESH_API_URL || '').trim().replace(/\/$/, '');
  let apiBaseUrl = '';
  try {
    if (raw && new URL(raw).protocol === 'https:') apiBaseUrl = raw;
  } catch (_) {}
  res.setHeader('Cache-Control', 'no-store');
  return res.status(200).json({apiBaseUrl, configured: Boolean(apiBaseUrl)});
};
