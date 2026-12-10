//! Rust hot paths for dibaso, free of Python so `libs/dibaso_rust_bindings` stays a thin PyO3 layer; this file holds master-data contact normalisation.

use deunicode::deunicode;
use rayon::prelude::*;
use sha2::{Digest, Sha256};
use std::collections::HashMap;

pub mod canonical;
pub mod logging;
pub mod matching;
pub mod phonetic;
pub mod redact;
pub mod sandbox;
pub mod workflow_projection;

const TITLES: [&str; 16] = [
    "PROF", "DR", "MED", "DIPL", "ING", "MAG", "LIC", "HERR", "FRAU", "HR", "FR", "MR", "MRS",
    "MS", "MISS", "MME",
];

pub struct NameToken {
    pub token: String,
    pub is_initial: bool,
}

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
    pub surname_norm: String,
    pub given_names_norm: String,
    pub given_name_tokens: Vec<NameToken>,
    pub title: String,
    pub surname_cologne: String,
}

pub fn canonical_token(value: &str) -> String {
    deunicode(value)
        .to_uppercase()
        .split(|c: char| !c.is_ascii_alphanumeric())
        .filter(|word| !word.is_empty())
        .collect::<Vec<_>>()
        .join(" ")
}

fn strip_title<'a>(words: &'a [&'a str]) -> (&'a [&'a str], &'a [&'a str]) {
    words.split_at(
        words
            .iter()
            .take_while(|word| TITLES.contains(word))
            .count(),
    )
}

/// `place_aliases` maps `ALIAS:CC` (any case) to the canonical city name, returned upper-cased.
pub fn normalize_contact(
    country_code: &str,
    street_line: &str,
    postal_code: &str,
    city: &str,
    first_name: &str,
    last_name: &str,
    place_aliases: &HashMap<String, String>,
) -> ContactNormalization {
    let country_code = canonical_token(country_code);
    let postal_code = canonical_token(postal_code);
    let street_line = canonical_token(street_line);
    let city = canonical_token(city);
    let alias = format!("{city}:{country_code}");
    let city = place_aliases
        .iter()
        .find(|(key, _)| key.to_uppercase() == alias)
        .map_or(city, |(_, canonical)| canonical.to_uppercase());
    let first = canonical_token(first_name);
    let last = canonical_token(last_name);
    let words: Vec<&str> = first
        .split_whitespace()
        .chain(last.split_whitespace())
        .collect();
    let (title, name) = strip_title(&words);
    let (given, surname) = name.split_at(
        name.len()
            .saturating_sub(last.split_whitespace().count().max(1)),
    );
    let surname_norm = surname.join(" ");
    let surname_cologne = phonetic::cologne(&surname_norm);
    let first_name_key = first.replace(' ', "");
    let last_name_key = last.replace(' ', "");
    let full_name_key = format!("{first_name_key}|{last_name_key}");
    let address = format!("{country_code}|{postal_code}|{city}|{street_line}");
    ContactNormalization {
        phonetic_tokens: vec![
            full_name_key.clone(),
            format!("LN:{last_name_key}"),
            format!("FN:{first_name_key}"),
            format!("CLN:{surname_cologne}"),
        ],
        address_hash: format!("{:x}", Sha256::digest(address)),
        given_names_norm: given.join(" "),
        given_name_tokens: given
            .iter()
            .map(|token| NameToken {
                token: token.to_string(),
                is_initial: token.len() == 1,
            })
            .collect(),
        title: title.join(" "),
        country_code,
        postal_code,
        city,
        street_line,
        first_name_key,
        last_name_key,
        full_name_key,
        surname_norm,
        surname_cologne,
    }
}

pub fn sum_squares(n: u64) -> u128 {
    (0..n)
        .into_par_iter()
        .map(|i| (i as u128) * (i as u128))
        .sum()
}

#[cfg(test)]
mod tests {
    use super::*;

    fn normalize(
        city: &str,
        first: &str,
        last: &str,
        aliases: &[(&str, &str)],
    ) -> ContactNormalization {
        let aliases = aliases
            .iter()
            .map(|(k, v)| (k.to_string(), v.to_string()))
            .collect();
        normalize_contact("CH", "Rue du Rhône 42", "1204", city, first, last, &aliases)
    }

    #[test]
    fn canonical_token_folds_to_ascii_words() {
        for (raw, expected) in [
            ("  hello   world  ", "HELLO WORLD"),
            ("Rue du Rhône 42", "RUE DU RHONE 42"),
            ("Dragoș-Ovidiu", "DRAGOS OVIDIU"),
            ("Gdańsk", "GDANSK"),
            ("", ""),
        ] {
            assert_eq!(canonical_token(raw), expected);
        }
    }

    #[test]
    fn city_resolves_only_through_aliases() {
        let aliases = [("genf:ch", "Geneve"), ("DANZIG:PL", "GDANSK"), ("bad", "X")];
        assert_eq!(normalize("Genf", "Max", "Meier", &aliases).city, "GENEVE");
        assert_eq!(normalize("Genève", "Max", "Meier", &aliases).city, "GENEVE");
        assert_eq!(normalize("Genf", "Max", "Meier", &[]).city, "GENF");
        assert_eq!(normalize("Danzig", "Max", "Meier", &aliases).city, "DANZIG");
    }

    #[test]
    fn strips_every_leading_title_word() {
        for (name, title, rest) in [
            ("PROF DR ANNA WEBER", "PROF DR", "ANNA WEBER"),
            (
                "DIPL ING DR MED MAX MUSTER",
                "DIPL ING DR MED",
                "MAX MUSTER",
            ),
            ("MRS", "MRS", ""),
            ("DRAGOS DR DINICUT", "", "DRAGOS DR DINICUT"),
            ("", "", ""),
        ] {
            let words: Vec<&str> = name.split_whitespace().collect();
            let (t, r) = strip_title(&words);
            assert_eq!(
                (t.join(" "), r.join(" ")),
                (title.into(), rest.into()),
                "{name}"
            );
        }
    }

    #[test]
    fn surname_keeps_every_last_name_word() {
        for (first, last, title, given, surname) in [
            ("Prof. Dr. Anna", "Weber", "PROF DR", "ANNA", "WEBER"),
            (
                "Hans",
                "Müller-Lüdenscheid",
                "",
                "HANS",
                "MULLER LUDENSCHEID",
            ),
            ("Ursula", "von der Leyen", "", "URSULA", "VON DER LEYEN"),
            ("", "Prof. Dr. Anna Weber", "PROF DR", "", "ANNA WEBER"),
            ("Madonna", "", "", "", "MADONNA"),
            ("", "", "", "", ""),
        ] {
            let r = normalize("Bern", first, last, &[]);
            assert_eq!(
                (
                    r.title.as_str(),
                    r.given_names_norm.as_str(),
                    r.surname_norm.as_str()
                ),
                (title, given, surname),
                "{first} {last}"
            );
        }
    }

    #[test]
    fn splits_title_given_names_and_surname() {
        let r = normalize("Genf", "Dr. Dragos-Ovidiu H.", "Dinicut", &[]);
        assert_eq!(r.title, "DR");
        assert_eq!(r.given_names_norm, "DRAGOS OVIDIU H");
        let initials: Vec<_> = r
            .given_name_tokens
            .iter()
            .map(|t| (t.token.as_str(), t.is_initial))
            .collect();
        assert_eq!(
            initials,
            [("DRAGOS", false), ("OVIDIU", false), ("H", true)]
        );
        assert_eq!(r.surname_norm, "DINICUT");
        assert_eq!(r.full_name_key, "DRDRAGOSOVIDIUH|DINICUT");
        assert_eq!(
            r.phonetic_tokens,
            [
                "DRDRAGOSOVIDIUH|DINICUT",
                "LN:DINICUT",
                "FN:DRDRAGOSOVIDIUH",
                "CLN:2642"
            ]
        );
    }

    #[test]
    fn address_hash_is_sha256_of_canonical_address() {
        let r = normalize("Genève", "Max", "Meier", &[]);
        let expected = format!("{:x}", Sha256::digest("CH|1204|GENEVE|RUE DU RHONE 42"));
        assert_eq!(r.address_hash, expected);
    }

    #[test]
    fn spelling_variants_share_the_surname_code() {
        assert_eq!(
            normalize("Bern", "Hans", "Meyer", &[]).surname_cologne,
            normalize("Bern", "Hans", "Meier", &[]).surname_cologne
        );
    }

    #[test]
    fn sum_squares_counts_from_zero() {
        assert_eq!([0, 1, 4].map(sum_squares), [0, 0, 14]);
    }
}
