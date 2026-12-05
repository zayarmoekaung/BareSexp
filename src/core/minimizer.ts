// Minimizer: reduces descriptions to compact kebab-case tokens.
//
// The output must keep the meaning of the description: only low-value words (articles,
// auxiliaries, pronouns, filler) are dropped. Numbers and negations are always kept, and
// there is no word or length cap that could cut off the end of an instruction
// ("do not delete files older than 7 days" must keep "7 days").
//
// Keep in sync with python/src/baresexp/minimizer.py: same word lists, same rules, same output.

const stopWords = new Set([
  'a', 'an', 'and', 'the', 'for', 'to', 'of', 'in', 'on', 'with',
  'from', 'into', 'about', 'this', 'that', 'these', 'those',
  'latest', 'recent', 'new', 'very', 'your', 'our', 'their',
  'its', 'is', 'are', 'be', 'been', 'being', 'will', 'can',
  'could', 'should', 'would', 'use', 'using', 'used', 'or',
  // pronouns and filler: they carry no instruction
  'i', 'me', 'my', 'you', 'we', 'us', 'it', 'please', 'kindly', 'just', 'really',
  'basically', 'actually',
]);

// Never dropped, even if the stop word list above ever grows to include them.
const keepAlways = new Set(['not', 'no', 'never', 'none', 'nor', 'without', 'cannot']);

// Phrases that add nothing: "in order to answer" means "answer".
const fillerPhrases = /\b(?:in order to|make sure(?: that| to)?|be sure to)\b/gi;

// can't -> can not, won't -> will not, don't -> do not; other suffixes ('s, 're, 'll) are dropped.
const contractions: Array<[RegExp, string]> = [
  [/\bcan['’]t\b/gi, 'can not'],
  [/\bwon['’]t\b/gi, 'will not'],
  [/n['’]t\b/gi, ' not'],
  [/['’](?:s|re|ll|ve|d|m)\b/gi, ''],
];

// A token is a number (with decimals and an optional %), or an ASCII word (hyphens inside allowed).
const tokenPattern = /[0-9]+(?:\.[0-9]+)*%?|[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*/g;

export function minimizeDescription(text: string): string {
  for (const [pattern, replacement] of contractions) {
    text = text.replace(pattern, replacement);
  }
  text = text.replace(fillerPhrases, ' ');
  const tokens = text.match(tokenPattern) ?? [];

  if (tokens.length === 0) {
    return 'desc';
  }

  const words = tokens.filter(isKept).map((token) => token.toLowerCase());

  if (words.length === 0) {
    // only stop words, e.g. "Use it": keep them rather than return nothing
    return normalizeToKebabCase(tokens.join(' ')) || 'desc';
  }

  return words.join('-');
}

function isKept(token: string): boolean {
  const lower = token.toLowerCase();
  if (keepAlways.has(lower) || /^[0-9]/.test(token)) {
    return true;
  }
  return token.length > 1 && !stopWords.has(lower);
}

export function minimizeFieldName(field: string): string {
  return normalizeToKebabCase(field).slice(0, 40);
}

function normalizeToKebabCase(value: string): string {
  return value
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '');
}
