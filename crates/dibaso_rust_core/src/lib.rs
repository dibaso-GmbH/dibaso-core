//! dibaso_rust_core
//!
//! Pure Rust, performance-critical logic lives here. Keep this crate free of Python
//! bindings so it can be reused by:
//! - PyO3 extension modules (see libs/dibaso_rust_bindings/)
//! - native Rust services
//!
//! Rule of thumb: do the heavy lifting in Rust, return compact results to callers.

use rayon::prelude::*;
use deunicode::deunicode;
use sha2::{Digest, Sha256};
use serde::Deserialize;
use std::collections::HashMap;
use std::sync::LazyLock;

#[cfg(feature = "libpostal")]
mod postal_normalize;

pub mod canonical;
pub mod logging;
pub mod matching;
pub mod phonetic;
pub mod redact;
pub mod sandbox;
pub mod workflow_projection;

// ---------------------------------------------------------------------------
// PlaceAliasResolver — injectable place-name resolution (L6)
// ---------------------------------------------------------------------------

#[derive(Debug, Clone)]
pub struct PlaceResolution {
    pub canonical_name: String,
    pub geoname_id: Option<u64>,
    pub confidence: f32,
}

/// Object-safe trait for resolving place exonyms (e.g. Genf → Genève).
/// Implementations: HashMapPlaceResolver (in-memory), future DB-backed.
pub trait PlaceAliasResolver {
    fn resolve_place(&self, raw_city: &str, country_code: &str) -> Option<PlaceResolution>;
}

/// In-memory resolver backed by a HashMap. Loaded at service startup from
/// the semantic_place_alias database table.
pub struct HashMapPlaceResolver {
    /// Key: (UPPER(alias), country_code) → PlaceResolution
    aliases: HashMap<(String, String), PlaceResolution>,
}

impl HashMapPlaceResolver {
    pub fn new() -> Self {
        Self { aliases: HashMap::new() }
    }

    /// Insert a single alias mapping.
    pub fn insert(
        &mut self,
        alias: &str,
        country_code: &str,
        canonical_name: &str,
        geoname_id: Option<u64>,
    ) {
        self.aliases.insert(
            (alias.to_uppercase(), country_code.to_uppercase()),
            PlaceResolution {
                canonical_name: canonical_name.to_uppercase(),
                geoname_id,
                confidence: 1.0,
            },
        );
    }
}

impl PlaceAliasResolver for HashMapPlaceResolver {
    fn resolve_place(&self, raw_city: &str, country_code: &str) -> Option<PlaceResolution> {
        let key = (raw_city.to_uppercase(), country_code.to_uppercase());
        self.aliases.get(&key).cloned()
    }
}

// ---------------------------------------------------------------------------
// Title prefix config — parsed once from the embedded TOML at first use
// ---------------------------------------------------------------------------

static TITLE_PREFIXES_TOML: &str = include_str!("title_prefixes.toml");

#[derive(Debug, Deserialize)]
struct TitlePrefixFile {
    title_prefixes: TitlePrefixesRaw,
}

#[derive(Debug, Deserialize)]
struct TitlePrefixesRaw {
    strip: Vec<String>,
}

/// Parsed, uppercased title prefix list ready for greedy matching.
struct TitlePrefixConfig {
    /// Title prefixes sorted longest-first for greedy matching.
    prefixes: Vec<String>,
}

static TITLE_CONFIG: LazyLock<TitlePrefixConfig> = LazyLock::new(|| {
    let file: TitlePrefixFile = toml::from_str(TITLE_PREFIXES_TOML)
        .expect("title_prefixes.toml must be valid TOML");

    let mut prefixes: Vec<String> = file
        .title_prefixes
        .strip
        .iter()
        .map(|p| p.to_uppercase())
        .collect();
    // Sort longest first so "PROF. DR." matches before "PROF." or "DR."
    prefixes.sort_by(|a, b| b.len().cmp(&a.len()));

    TitlePrefixConfig { prefixes }
});

// ---------------------------------------------------------------------------
// Name token types
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, PartialEq)]
pub struct NameToken {
    pub token: String,
    pub is_initial: bool,
}

#[derive(Debug, Clone)]
pub struct ContactNormalization {
    pub country_code: String,
    pub postal_code: String,
    pub city: String,
    pub street_line: String,
    pub first_name_key: String,
    pub last_name_key: String,
    pub full_name_key: String,
    pub phonetic_tokens: Vec<String>,
    pub address_hash: String,
    // New fields from L1
    pub surname_norm: String,
    pub given_names_norm: String,
    pub given_name_tokens: Vec<NameToken>,
    pub title: String,
    // L3 field
    pub surname_cologne: String,
}

// ---------------------------------------------------------------------------
// Canonical token — shared text normalisation
// ---------------------------------------------------------------------------

pub fn canonical_token(value: &str) -> String {
    let ascii = deunicode(value);
    let upper = ascii.to_uppercase();
    let mut out = String::with_capacity(upper.len());
    let mut prev_space = false;
    for ch in upper.chars() {
        if ch.is_ascii_alphanumeric() {
            out.push(ch);
            prev_space = false;
        } else if !prev_space {
            out.push(' ');
            prev_space = true;
        }
    }
    out.trim().split_whitespace().collect::<Vec<_>>().join(" ")
}

// ---------------------------------------------------------------------------
// Title stripping
// ---------------------------------------------------------------------------

/// Strip title prefixes from a canonical (uppercased) full name string.
/// Returns (stripped_name, extracted_title).
fn strip_title(canonical_name: &str) -> (String, String) {
    let config = &TITLE_CONFIG;
    for prefix in &config.prefixes {
        // Match with the period-stripped version too (e.g. "DR" matches "DR.")
        let prefix_no_dot = prefix.trim_end_matches('.');
        for candidate in [prefix.as_str(), prefix_no_dot] {
            if candidate.is_empty() {
                continue;
            }
            if canonical_name.starts_with(candidate) {
                let rest = &canonical_name[candidate.len()..];
                // Must be followed by whitespace or end-of-string
                if rest.is_empty() || rest.starts_with(' ') {
                    let stripped = rest.trim().to_string();
                    return (stripped, candidate.trim_end_matches('.').to_string());
                }
                // Also handle "DR." with the dot included in input
                if rest.starts_with('.') {
                    let after_dot = rest[1..].trim();
                    return (after_dot.to_string(), candidate.trim_end_matches('.').to_string());
                }
            }
        }
    }
    (canonical_name.to_string(), String::new())
}

// ---------------------------------------------------------------------------
// Name pre-processing: hyphen normalization, initial detection, tokenization
// ---------------------------------------------------------------------------

/// Split a name into given name tokens and surname.
/// Given names: hyphens replaced with spaces, then tokenized.
/// Surname: kept as-is (hyphens preserved).
fn preprocess_name(first_name_canon: &str, last_name_canon: &str) -> (Vec<NameToken>, String, String) {
    // Given names: replace hyphens with spaces, then tokenize
    let given_expanded = first_name_canon.replace('-', " ");
    let given_tokens: Vec<NameToken> = given_expanded
        .split_whitespace()
        .filter(|t| !t.is_empty())
        .map(|t| {
            let is_initial = t.len() == 1
                || (t.len() == 2 && t.ends_with('.'));
            let clean = t.trim_end_matches('.').to_string();
            NameToken {
                token: clean,
                is_initial,
            }
        })
        .collect();

    let given_names_norm = given_tokens
        .iter()
        .map(|t| t.token.as_str())
        .collect::<Vec<_>>()
        .join(" ");

    // Surname: keep as-is (no hyphen removal)
    let surname_norm = last_name_canon.to_string();

    (given_tokens, given_names_norm, surname_norm)
}

// ---------------------------------------------------------------------------
// Cologne phonetic (Kölner Phonetik) — German phonetic algorithm
// ---------------------------------------------------------------------------

/// Compute the Cologne phonetic code for a string.
/// Reference: Hans Joachim Postel, 1969.
/// This implementation operates on the uppercased ASCII transliteration.
pub fn cologne_phonetic(input: &str) -> String {
    let ascii = deunicode(input).to_uppercase();
    let chars: Vec<char> = ascii.chars().filter(|c| c.is_ascii_alphabetic()).collect();
    if chars.is_empty() {
        return String::new();
    }

    let mut codes: Vec<u8> = Vec::with_capacity(chars.len());

    for (i, &ch) in chars.iter().enumerate() {
        let prev = if i > 0 { Some(chars[i - 1]) } else { None };
        let next = if i + 1 < chars.len() { Some(chars[i + 1]) } else { None };

        let code: u8 = match ch {
            'A' | 'E' | 'I' | 'O' | 'U'
            | 'J' | 'Y' => 0,
            'H' => 255, // placeholder — ignored
            'B' | 'P' => 1,
            'F' | 'V' | 'W' => 3,
            'G' | 'K' | 'Q' => 4,
            'L' => 5,
            'M' | 'N' => 6,
            'R' => 7,
            'S' | 'Z' => 8,
            'D' | 'T' => {
                match next {
                    Some('C') | Some('S') | Some('Z') => 8,
                    _ => 2,
                }
            }
            'C' => {
                if i == 0 {
                    // Initial C
                    match next {
                        Some('A') | Some('H') | Some('K')
                        | Some('L') | Some('O') | Some('Q')
                        | Some('R') | Some('U') | Some('X') => 4,
                        _ => 8,
                    }
                } else {
                    match prev {
                        Some('S') | Some('Z') => 8,
                        _ => match next {
                            Some('A') | Some('H') | Some('K')
                            | Some('O') | Some('Q') | Some('U')
                            | Some('X') => 4,
                            _ => 8,
                        },
                    }
                }
            }
            'X' => {
                match prev {
                    Some('C') | Some('K') | Some('Q') => 8,
                    _ => 48, // special: expands to 4+8
                }
            }
            _ => 255, // unknown — skip
        };
        codes.push(code);
    }

    // Build output: suppress consecutive duplicates, then drop leading zeros (except pos 0 kept as '0')
    let mut result = String::with_capacity(codes.len());
    let mut prev_code: u8 = 255;
    for (i, &code) in codes.iter().enumerate() {
        if code == 255 {
            continue; // skip H and unknowns
        }
        if code == 48 {
            // X expansion: 4 then 8
            if prev_code != 4 {
                result.push('4');
            }
            if prev_code != 8 {
                result.push('8');
            }
            prev_code = 8;
            continue;
        }
        if code == prev_code {
            continue; // suppress consecutive duplicates
        }
        // Drop zeros except at position 0
        if code == 0 && i > 0 {
            prev_code = code;
            continue;
        }
        result.push((b'0' + code) as char);
        prev_code = code;
    }

    // If the first character maps to 0, keep it; otherwise result already starts correctly
    if result.is_empty() {
        "0".to_string()
    } else {
        result
    }
}

// ---------------------------------------------------------------------------
// Alias-based city and street canonicalization
// ---------------------------------------------------------------------------

fn canonical_city(country_code: &str, city: &str, resolver: Option<&dyn PlaceAliasResolver>) -> String {
    let c = canonical_token(city);
    // PlaceAliasResolver (GeoNames data) is the sole source for exonym resolution.
    // Without a resolver, city passes through as canonical_token output.
    if let Some(r) = resolver {
        if let Some(res) = r.resolve_place(&c, country_code) {
            return res.canonical_name;
        }
    }
    c
}

fn canonical_street(_country_code: &str, street: &str) -> String {
    let s = canonical_token(street);
    // When libpostal is available, use it for address text normalization
    // (abbreviation expansion, multilingual forms, punctuation cleanup).
    #[cfg(feature = "libpostal")]
    {
        if let Some(normalized) = postal_normalize::try_normalize_street(&s) {
            return normalized;
        }
    }
    // Fallback: canonical_token only (ASCII, uppercased, whitespace-normalized).
    s
}

// ---------------------------------------------------------------------------
// Main normalization entry point
// ---------------------------------------------------------------------------

pub fn normalize_contact(
    country_code: &str,
    street_line: &str,
    postal_code: &str,
    city: &str,
    first_name: &str,
    last_name: &str,
) -> ContactNormalization {
    normalize_contact_with_resolver(country_code, street_line, postal_code, city, first_name, last_name, None)
}

pub fn normalize_contact_with_resolver(
    country_code: &str,
    street_line: &str,
    postal_code: &str,
    city: &str,
    first_name: &str,
    last_name: &str,
    resolver: Option<&dyn PlaceAliasResolver>,
) -> ContactNormalization {
    let cc = canonical_token(country_code);
    let postal = canonical_token(postal_code);
    let city_norm = canonical_city(&cc, city, resolver);
    let street = canonical_street(&cc, street_line);

    // Step 1: canonical tokens for the name parts
    let first_canon = canonical_token(first_name);
    let last_canon = canonical_token(last_name);

    // Step 2: strip title from the combined name
    let combined = format!("{} {}", first_canon, last_canon);
    let (stripped, title) = strip_title(&combined);

    // Step 3: re-split into given / surname after title stripping
    // The surname is the last token of the stripped name
    let parts: Vec<&str> = stripped.split_whitespace().collect();
    let (given_part, surname_part) = if parts.len() > 1 {
        let surname = parts[parts.len() - 1];
        let given = parts[..parts.len() - 1].join(" ");
        (given, surname.to_string())
    } else if parts.len() == 1 {
        // Only one token — treat as surname with empty given name
        (String::new(), parts[0].to_string())
    } else {
        (String::new(), String::new())
    };

    // Step 4: name pre-processing (hyphen normalization, initial detection)
    let (given_name_tokens, given_names_norm, surname_norm) =
        preprocess_name(&given_part, &surname_part);

    // Step 5: generate keys
    let first_key = first_canon.replace(' ', "");
    let last_key = last_canon.replace(' ', "");

    // L3-T6: Cologne phonetic code for the surname
    let surname_cologne = cologne_phonetic(&surname_norm);

    // full_name_key uses the raw canonical keys — no more hardcoded folding.
    // MEYER and MEIER now produce the same Cologne code ("67"),
    // so dedup happens via phonetic matching, not string replacement.
    let full_name_key = format!("{}|{}", first_key, last_key);
    let phonetic_tokens = vec![
        full_name_key.clone(),
        format!("LN:{}", last_key),
        format!("FN:{}", first_key),
        format!("CLN:{}", surname_cologne),
    ];

    let payload = format!("{}|{}|{}|{}", cc, postal, city_norm, street);
    let address_hash = format!("{:x}", Sha256::digest(payload.as_bytes()));

    ContactNormalization {
        country_code: cc,
        postal_code: postal,
        city: city_norm,
        street_line: street,
        first_name_key: first_key,
        last_name_key: last_key,
        full_name_key,
        phonetic_tokens,
        address_hash,
        surname_norm,
        given_names_norm,
        given_name_tokens,
        title,
        surname_cologne,
    }
}

/// Example CPU-bound function: sum of squares 0..n in parallel.
pub fn sum_squares(n: u64) -> u128 {
    (0..n)
        .into_par_iter()
        .map(|i| (i as u128) * (i as u128))
        .sum()
}

// ---------------------------------------------------------------------------
// Tests
// ---------------------------------------------------------------------------

#[cfg(test)]
mod tests {
    use super::*;

    // -- canonical_token tests --

    #[test]
    fn test_canonical_token_basic() {
        assert_eq!(canonical_token("Hello World"), "HELLO WORLD");
    }

    #[test]
    fn test_canonical_token_accents() {
        assert_eq!(canonical_token("Genève"), "GENEVE");
        assert_eq!(canonical_token("Zürich"), "ZURICH");
        assert_eq!(canonical_token("Müller"), "MULLER");
    }

    #[test]
    fn test_canonical_token_multiple_spaces() {
        assert_eq!(canonical_token("  hello   world  "), "HELLO WORLD");
    }

    #[test]
    fn test_canonical_token_empty() {
        assert_eq!(canonical_token(""), "");
    }

    #[test]
    fn test_canonical_token_special_chars() {
        assert_eq!(canonical_token("Rue du Rhône 42"), "RUE DU RHONE 42");
    }

    // -- canonical_city tests (resolver-based, no hardcoded aliases) --

    fn ch_resolver() -> HashMapPlaceResolver {
        let mut r = HashMapPlaceResolver::new();
        r.insert("GENF", "CH", "GENEVE", Some(2660646));
        r.insert("GENEVA", "CH", "GENEVE", Some(2660646));
        r.insert("GENEVE", "CH", "GENEVE", Some(2660646));
        r.insert("ZUERICH", "CH", "ZURICH", Some(2657896));
        r.insert("ZURICH", "CH", "ZURICH", Some(2657896));
        r
    }

    #[test]
    fn test_canonical_city_genf() {
        let r = ch_resolver();
        assert_eq!(canonical_city("CH", "Genf", Some(&r)), "GENEVE");
    }

    #[test]
    fn test_canonical_city_geneva() {
        let r = ch_resolver();
        assert_eq!(canonical_city("CH", "Geneva", Some(&r)), "GENEVE");
    }

    #[test]
    fn test_canonical_city_geneve_accent() {
        // Genève → deunicode → GENEVE — works without resolver too
        assert_eq!(canonical_city("CH", "Genève", None), "GENEVE");
    }

    #[test]
    fn test_canonical_city_zurich() {
        let r = ch_resolver();
        assert_eq!(canonical_city("CH", "Zuerich", Some(&r)), "ZURICH");
        // Zürich → deunicode → ZURICH — works without resolver
        assert_eq!(canonical_city("CH", "Zürich", None), "ZURICH");
    }

    #[test]
    fn test_canonical_city_without_resolver_passes_through() {
        // Without a resolver, exonyms are NOT resolved
        assert_eq!(canonical_city("CH", "Genf", None), "GENF");
        assert_eq!(canonical_city("CH", "Zuerich", None), "ZUERICH");
        // But accented forms still normalize via deunicode
        assert_eq!(canonical_city("CH", "Genève", None), "GENEVE");
    }

    #[test]
    fn test_canonical_city_unknown() {
        assert_eq!(canonical_city("CH", "Bern", None), "BERN");
    }

    #[test]
    fn test_canonical_city_non_ch() {
        assert_eq!(canonical_city("DE", "Genf", None), "GENF");
    }

    // -- canonical_city with resolver --

    #[test]
    fn test_canonical_city_resolver_priority() {
        let mut resolver = HashMapPlaceResolver::new();
        resolver.insert("HERMANNSTADT", "RO", "SIBIU", Some(667268));
        // Resolver takes priority over aliases.toml
        assert_eq!(canonical_city("RO", "Hermannstadt", Some(&resolver)), "SIBIU");
    }

    #[test]
    fn test_canonical_city_resolver_miss_passes_through() {
        let resolver = HashMapPlaceResolver::new(); // empty
        // Without aliases.toml fallback, unresolved cities pass through
        assert_eq!(canonical_city("CH", "Genf", Some(&resolver)), "GENF");
    }

    #[test]
    fn test_canonical_city_resolver_genf_override() {
        let mut resolver = HashMapPlaceResolver::new();
        resolver.insert("GENF", "CH", "GENEVE", Some(2660646));
        assert_eq!(canonical_city("CH", "Genf", Some(&resolver)), "GENEVE");
    }

    // -- canonical_street tests (canonical_token only; libpostal behind feature flag) --

    #[test]
    fn test_canonical_street_rue_du_rhone() {
        // Without libpostal, street is just canonical_token'd (no alias resolution)
        assert_eq!(canonical_street("CH", "Rue du Rhône 42"), "RUE DU RHONE 42");
    }

    #[test]
    fn test_canonical_street_rhonestrasse() {
        assert_eq!(canonical_street("CH", "Rhonestrasse 15"), "RHONESTRASSE 15");
    }

    #[test]
    fn test_canonical_street_rue_de_lausanne() {
        assert_eq!(canonical_street("CH", "Rue de Lausanne"), "RUE DE LAUSANNE");
    }

    #[test]
    fn test_canonical_street_unknown() {
        assert_eq!(canonical_street("CH", "Bahnhofstrasse 1"), "BAHNHOFSTRASSE 1");
    }

    #[test]
    fn test_canonical_street_non_ch() {
        assert_eq!(canonical_street("DE", "Rue du Rhône 42"), "RUE DU RHONE 42");
    }

    // -- title stripping tests --

    #[test]
    fn test_strip_title_dr() {
        let (name, title) = strip_title("DR MAX MUSTER");
        assert_eq!(name, "MAX MUSTER");
        assert_eq!(title, "DR");
    }

    #[test]
    fn test_strip_title_prof_dr() {
        let (name, title) = strip_title("PROF. DR. ANNA SCHMIDT");
        assert_eq!(name, "ANNA SCHMIDT");
        assert_eq!(title, "PROF. DR");
    }

    #[test]
    fn test_strip_title_dipl_ing() {
        let (name, title) = strip_title("DIPL.-ING. HANS PETER");
        assert_eq!(name, "HANS PETER");
        assert_eq!(title, "DIPL.-ING");
    }

    #[test]
    fn test_strip_title_none() {
        let (name, title) = strip_title("MAX MUSTER");
        assert_eq!(name, "MAX MUSTER");
        assert_eq!(title, "");
    }

    #[test]
    fn test_strip_title_mr() {
        let (name, title) = strip_title("MR DRAGOS DINICUT");
        assert_eq!(name, "DRAGOS DINICUT");
        assert_eq!(title, "MR");
    }

    // -- hyphen normalization tests --

    #[test]
    fn test_hyphen_given_name() {
        let (tokens, given_norm, _) = preprocess_name("DRAGOS-OVIDIU", "DINICUT");
        assert_eq!(given_norm, "DRAGOS OVIDIU");
        assert_eq!(tokens.len(), 2);
        assert!(!tokens[0].is_initial);
        assert!(!tokens[1].is_initial);
    }

    #[test]
    fn test_hyphen_surname_preserved() {
        let (_, _, surname) = preprocess_name("ANNA", "MUELLER-LUEDENSCHEID");
        assert_eq!(surname, "MUELLER-LUEDENSCHEID");
    }

    // -- initial detection tests --

    #[test]
    fn test_initial_single_char() {
        let (tokens, _, _) = preprocess_name("H", "MUSTER");
        assert_eq!(tokens.len(), 1);
        assert_eq!(tokens[0].token, "H");
        assert!(tokens[0].is_initial);
    }

    #[test]
    fn test_initial_with_period() {
        let (tokens, _, _) = preprocess_name("H.", "MUSTER");
        assert_eq!(tokens.len(), 1);
        assert_eq!(tokens[0].token, "H");
        assert!(tokens[0].is_initial);
    }

    #[test]
    fn test_multiple_initials() {
        let (tokens, given_norm, _) = preprocess_name("D. O.", "DINICUT");
        assert_eq!(given_norm, "D O");
        assert_eq!(tokens.len(), 2);
        assert!(tokens[0].is_initial);
        assert!(tokens[1].is_initial);
    }

    #[test]
    fn test_non_initial() {
        let (tokens, _, _) = preprocess_name("DRAGOS", "DINICUT");
        assert_eq!(tokens.len(), 1);
        assert!(!tokens[0].is_initial);
    }

    // -- normalize_contact round-trip tests --

    #[test]
    fn test_normalize_contact_basic() {
        // Without resolver: Genève → GENEVE (deunicode), street is canonical_token only
        let r = normalize_contact("CH", "Rue du Rhône 42", "1204", "Genève", "Max", "Meier");
        assert_eq!(r.country_code, "CH");
        assert_eq!(r.postal_code, "1204");
        assert_eq!(r.city, "GENEVE"); // works via deunicode (è → e)
        assert_eq!(r.street_line, "RUE DU RHONE 42"); // canonical_token, no alias
        assert_eq!(r.first_name_key, "MAX");
        assert_eq!(r.last_name_key, "MEIER");
        assert_eq!(r.full_name_key, "MAX|MEIER");
        assert!(!r.address_hash.is_empty());
        assert!(!r.surname_cologne.is_empty());
    }

    #[test]
    fn test_normalize_contact_with_resolver_basic() {
        // With resolver: Genf (German exonym) → GENEVE
        let resolver = ch_resolver();
        let r = normalize_contact_with_resolver(
            "CH", "Rue du Rhône 42", "1204", "Genf", "Max", "Meier", Some(&resolver),
        );
        assert_eq!(r.city, "GENEVE");
        assert_eq!(r.street_line, "RUE DU RHONE 42");
    }

    #[test]
    fn test_normalize_contact_meyer_cologne_match() {
        // MEYER and MEIER produce the same Cologne code — dedup via phonetics
        let r1 = normalize_contact("CH", "Bahnhofstrasse 1", "8001", "Zürich", "Hans", "Meyer");
        let r2 = normalize_contact("CH", "Bahnhofstrasse 1", "8001", "Zürich", "Hans", "Meier");
        // last_name_key preserves original spellings (no more hardcoded folding)
        assert_eq!(r1.last_name_key, "MEYER");
        assert_eq!(r2.last_name_key, "MEIER");
        // But Cologne codes match
        assert_eq!(r1.surname_cologne, r2.surname_cologne);
        assert_eq!(r1.surname_norm, "MEYER");
        assert_eq!(r2.surname_norm, "MEIER");
    }

    #[test]
    fn test_normalize_contact_mueller() {
        let r = normalize_contact("DE", "Hauptstr. 1", "10115", "Berlin", "Anna", "Mueller");
        // No more hardcoded folding
        assert_eq!(r.last_name_key, "MUELLER");
        assert_eq!(r.surname_norm, "MUELLER");
        assert!(!r.surname_cologne.is_empty());
    }

    #[test]
    fn test_normalize_contact_title_stripping() {
        let resolver = ch_resolver();
        let r = normalize_contact_with_resolver(
            "CH", "Rue du Rhône 1", "1204", "Genf",
            "Dr. Dragos-Ovidiu", "Dinicut", Some(&resolver),
        );
        assert_eq!(r.title, "DR");
        assert_eq!(r.given_names_norm, "DRAGOS OVIDIU");
        assert_eq!(r.surname_norm, "DINICUT");
        assert_eq!(r.given_name_tokens.len(), 2);
        assert_eq!(r.given_name_tokens[0].token, "DRAGOS");
        assert!(!r.given_name_tokens[0].is_initial);
        assert_eq!(r.given_name_tokens[1].token, "OVIDIU");
        assert_eq!(r.city, "GENEVE"); // via resolver
    }

    #[test]
    fn test_normalize_contact_initial() {
        let r = normalize_contact("DE", "Str 1", "10115", "Berlin", "H.", "Muster");
        assert_eq!(r.given_name_tokens.len(), 1);
        assert_eq!(r.given_name_tokens[0].token, "H");
        assert!(r.given_name_tokens[0].is_initial);
    }

    #[test]
    fn test_normalize_contact_address_hash_deterministic() {
        let r1 = normalize_contact("CH", "Rue du Rhône 42", "1204", "Genève", "Max", "Meier");
        let r2 = normalize_contact("CH", "Rue du Rhône 42", "1204", "Genève", "Max", "Meier");
        assert_eq!(r1.address_hash, r2.address_hash);
    }

    // -- cologne_phonetic tests --

    #[test]
    fn test_cologne_meier_meyer() {
        // Both should produce the same Cologne code
        assert_eq!(cologne_phonetic("MEIER"), cologne_phonetic("MEYER"));
    }

    // ---------------------------------------------------------------
    // Diacritical normalization — purely algorithmic via deunicode.
    // No hardcoded aliases needed: ö→o, ü→u, ń→n, ș→s, etc.
    // ---------------------------------------------------------------

    #[test]
    fn test_diacritical_dragos() {
        assert_eq!(canonical_token("Dragoș"), "DRAGOS");
        assert_eq!(canonical_token("Dragos"), "DRAGOS");
    }

    #[test]
    fn test_diacritical_koln() {
        // ö → o via deunicode; "Köln" and "Cologne" are different words
        // (exonym resolution requires PlaceAliasResolver)
        assert_eq!(canonical_city("DE", "Köln", None), "KOLN");
    }

    #[test]
    fn test_diacritical_munchen() {
        assert_eq!(canonical_city("DE", "München", None), "MUNCHEN");
    }

    #[test]
    fn test_diacritical_gdansk() {
        assert_eq!(canonical_city("PL", "Gdańsk", None), "GDANSK");
    }

    #[test]
    fn test_diacritical_timisoara() {
        // ș → s, ț → t — Romanian diacriticals
        assert_eq!(canonical_token("Timișoara"), "TIMISOARA");
    }

    #[test]
    fn test_normalize_contact_dragos_diacritics() {
        let r1 = normalize_contact("RO", "Str. Mihai Viteazul 10", "300222", "Timișoara", "Dragoș", "Dinicu");
        let r2 = normalize_contact("RO", "Str. Mihai Viteazul 10", "300222", "Timișoara", "Dragos", "Dinicu");
        assert_eq!(r1.first_name_key, "DRAGOS");
        assert_eq!(r2.first_name_key, "DRAGOS");
        assert_eq!(r1.full_name_key, r2.full_name_key, "Dragoș and Dragos produce same key");
        assert_eq!(r1.address_hash, r2.address_hash, "same address hash");
        assert_eq!(r1.surname_cologne, r2.surname_cologne, "same Cologne code");
    }

    // ---------------------------------------------------------------
    // Exonym resolution — requires PlaceAliasResolver (GeoNames data).
    // Danzig≠Gdańsk, Cologne≠Köln, Munich≠München are DIFFERENT WORDS,
    // not diacritical variants. They must come from a lookup table.
    // ---------------------------------------------------------------

    #[test]
    fn test_exonym_danzig_gdansk_via_resolver() {
        let mut resolver = HashMapPlaceResolver::new();
        resolver.insert("DANZIG", "PL", "GDANSK", Some(3099434));
        resolver.insert("GDANSK", "PL", "GDANSK", Some(3099434));

        assert_eq!(canonical_city("PL", "Danzig", Some(&resolver)), "GDANSK");
        assert_eq!(canonical_city("PL", "Gdańsk", Some(&resolver)), "GDANSK");
    }

    #[test]
    fn test_exonym_cologne_koln_via_resolver() {
        let mut resolver = HashMapPlaceResolver::new();
        resolver.insert("COLOGNE", "DE", "KOLN", Some(2886242));
        resolver.insert("KOLN", "DE", "KOLN", Some(2886242));

        assert_eq!(canonical_city("DE", "Cologne", Some(&resolver)), "KOLN");
        assert_eq!(canonical_city("DE", "Köln", Some(&resolver)), "KOLN");
    }

    #[test]
    fn test_exonym_munich_muenchen_via_resolver() {
        let mut resolver = HashMapPlaceResolver::new();
        resolver.insert("MUNICH", "DE", "MUNCHEN", Some(2867714));
        resolver.insert("MUNCHEN", "DE", "MUNCHEN", Some(2867714));

        assert_eq!(canonical_city("DE", "Munich", Some(&resolver)), "MUNCHEN");
        assert_eq!(canonical_city("DE", "München", Some(&resolver)), "MUNCHEN");
    }

    #[test]
    fn test_exonym_without_resolver_passes_through() {
        // Without a resolver, exonyms are NOT resolved — they pass through as-is
        // "Cologne" ≠ "KOLN" because it's a different word, not a diacritic variant
        assert_eq!(canonical_city("DE", "Cologne", None), "COLOGNE");
        assert_eq!(canonical_city("DE", "Munich", None), "MUNICH");
        assert_eq!(canonical_city("PL", "Danzig", None), "DANZIG");
    }

    #[test]
    fn test_normalize_contact_with_resolver_danzig_gdansk() {
        let mut resolver = HashMapPlaceResolver::new();
        resolver.insert("DANZIG", "PL", "GDANSK", Some(3099434));
        resolver.insert("GDANSK", "PL", "GDANSK", Some(3099434));

        let r1 = normalize_contact_with_resolver("PL", "Dluga 1", "80-001", "Danzig", "Jan", "Kowalski", Some(&resolver));
        let r2 = normalize_contact_with_resolver("PL", "Dluga 1", "80-001", "Gdańsk", "Jan", "Kowalski", Some(&resolver));
        assert_eq!(r1.city, "GDANSK");
        assert_eq!(r2.city, "GDANSK");
        assert_eq!(r1.address_hash, r2.address_hash, "same address for Danzig vs Gdańsk");
    }

    #[test]
    fn test_cologne_mueller_muller() {
        assert_eq!(cologne_phonetic("MUELLER"), cologne_phonetic("MULLER"));
    }

    #[test]
    fn test_cologne_wikipedia_examples() {
        // Wikipedia Kölner Phonetik examples
        // Note: the Wikipedia example for "Müller-Lüdenscheidt" gives "65752"
        // which is for "Müller" alone; the full compound produces "65752682"
        // because the hyphen is stripped and the whole string is processed.
        assert_eq!(cologne_phonetic("Müller-Lüdenscheidt"), "65752682");
        assert_eq!(cologne_phonetic("Breschnew"), "17863");
    }

    #[test]
    fn test_cologne_empty() {
        assert_eq!(cologne_phonetic(""), "");
    }

    #[test]
    fn test_cologne_single_vowel() {
        assert_eq!(cologne_phonetic("A"), "0");
    }

    // -- sum_squares test --

    #[test]
    fn test_sum_squares() {
        assert_eq!(sum_squares(0), 0);
        assert_eq!(sum_squares(1), 0);
        assert_eq!(sum_squares(4), 0 + 1 + 4 + 9);
    }
}
