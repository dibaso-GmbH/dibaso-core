//! Phonetic encoders over the ASCII transliteration: Soundex, simplified Metaphone and Kölner Phonetik.

use deunicode::deunicode;
use rayon::prelude::*;

fn letters(input: &str) -> Vec<char> {
    deunicode(input)
        .to_uppercase()
        .chars()
        .filter(char::is_ascii_alphabetic)
        .collect()
}

fn is_vowel(c: char) -> bool {
    matches!(c, 'A' | 'E' | 'I' | 'O' | 'U')
}

fn soundex_code(c: char) -> char {
    match c {
        'B' | 'F' | 'P' | 'V' => '1',
        'C' | 'G' | 'J' | 'K' | 'Q' | 'S' | 'X' | 'Z' => '2',
        'D' | 'T' => '3',
        'L' => '4',
        'M' | 'N' => '5',
        'R' => '6',
        _ => '0',
    }
}

/// American Soundex: H and W are skipped without separating equal codes.
pub fn soundex(input: &str) -> String {
    let letters = letters(input);
    let Some(&first) = letters.first() else {
        return String::new();
    };
    let mut out = first.to_string();
    let mut last = soundex_code(first);
    for &c in letters[1..].iter().filter(|c| !matches!(c, 'H' | 'W')) {
        let code = soundex_code(c);
        if code != '0' && code != last {
            out.push(code);
            if out.len() == 4 {
                break;
            }
        }
        last = code;
    }
    format!("{out:0<4}")
}

fn push_new(out: &mut String, code: char) {
    if !out.ends_with(code) {
        out.push(code);
    }
}

pub fn metaphone(input: &str) -> String {
    let chars = letters(input);
    let n = chars.len();
    let mut out = String::new();
    let mut i = match chars.as_slice() {
        ['A', 'E', ..] | ['G' | 'K' | 'P', 'N', ..] | ['W', 'R', ..] => 1,
        ['X', ..] => {
            out.push('S');
            1
        }
        ['W', 'H', ..] => {
            out.push('W');
            2
        }
        _ => 0,
    };
    while i < n {
        let c = chars[i];
        let prev = i.checked_sub(1).map(|j| chars[j]);
        let next = chars.get(i + 1).copied();
        let after = chars.get(i + 2).copied();
        let (code, skip) = match c {
            'A' | 'E' | 'I' | 'O' | 'U' => (Some(c).filter(|_| i == 0), 0),
            'B' if i == n - 1 && prev == Some('M') => (None, 0),
            'C' if next == Some('I') && after == Some('A') => (Some('X'), 0),
            'C' | 'S' if next == Some('H') => (Some('X'), 1),
            'C' if matches!(next, Some('I' | 'E' | 'Y')) => (Some('S'), 0),
            'C' | 'Q' => (Some('K'), 0),
            'D' if next == Some('G') && matches!(after, Some('E' | 'I' | 'Y')) => (Some('J'), 1),
            'D' => (Some('T'), 0),
            'G' if next == Some('H') => (Some('F').filter(|_| !after.is_some_and(is_vowel)), 1),
            'G' if next == Some('N') => (None, 0),
            'G' if matches!(next, Some('I' | 'E' | 'Y')) => (Some('J'), 0),
            'G' => (Some('K'), 0),
            'H' => {
                let voiced = match (prev, next) {
                    (Some(p), Some(nx)) => !is_vowel(p) || is_vowel(nx),
                    (None, Some(nx)) => is_vowel(nx),
                    _ => false,
                };
                (Some('H').filter(|_| voiced), 0)
            }
            'K' if prev == Some('C') => (None, 0),
            'P' if next == Some('H') => (Some('F'), 1),
            'S' | 'T' if next == Some('I') && matches!(after, Some('O' | 'A')) => (Some('X'), 0),
            'T' if next == Some('H') => (Some('0'), 1),
            'V' => (Some('F'), 0),
            'W' | 'Y' if !next.is_some_and(is_vowel) => (None, 0),
            'X' => {
                push_new(&mut out, 'K');
                (Some('S'), 0)
            }
            'Z' => (Some('S'), 0),
            _ => (Some(c), 0),
        };
        if let Some(code) = code {
            push_new(&mut out, code);
        }
        i += 1 + skip;
    }
    out
}

pub fn cologne(input: &str) -> String {
    let chars = letters(input);
    if chars.is_empty() {
        return String::new();
    }
    let mut out = String::new();
    let mut last = None;
    for (i, &c) in chars.iter().enumerate() {
        let prev = i.checked_sub(1).map(|j| chars[j]);
        let next = chars.get(i + 1).copied();
        let code = match c {
            'A' | 'E' | 'I' | 'O' | 'U' | 'J' | 'Y' => 0,
            'B' | 'P' => 1,
            'D' | 'T' if matches!(next, Some('C' | 'S' | 'Z')) => 8,
            'D' | 'T' => 2,
            'F' | 'V' | 'W' => 3,
            'G' | 'K' | 'Q' => 4,
            'C' if i == 0
                && matches!(
                    next,
                    Some('A' | 'H' | 'K' | 'L' | 'O' | 'Q' | 'R' | 'U' | 'X')
                ) =>
            {
                4
            }
            'C' if i > 0
                && !matches!(prev, Some('S' | 'Z'))
                && matches!(next, Some('A' | 'H' | 'K' | 'O' | 'Q' | 'U' | 'X')) =>
            {
                4
            }
            'C' | 'S' | 'Z' => 8,
            'X' if matches!(prev, Some('C' | 'K' | 'Q')) => 8,
            'X' => {
                if last != Some(4) {
                    out.push('4');
                }
                if last != Some(8) {
                    out.push('8');
                }
                last = Some(8);
                continue;
            }
            'L' => 5,
            'M' | 'N' => 6,
            'R' => 7,
            _ => continue,
        };
        if last != Some(code) {
            if code != 0 || i == 0 {
                out.push(char::from(b'0' + code));
            }
            last = Some(code);
        }
    }
    if out.is_empty() {
        "0".to_string()
    } else {
        out
    }
}

/// `algo` is `soundex`, `metaphone` or `cologne`; any other value yields empty codes.
pub fn batch_encode(items: &[String], algo: &str) -> Vec<String> {
    let encode: fn(&str) -> String = match algo {
        "soundex" => soundex,
        "metaphone" => metaphone,
        "cologne" => cologne,
        _ => |_| String::new(),
    };
    items.par_iter().map(|s| encode(s)).collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn known_codes() {
        for (name, sx, mp, kp) in [
            ("", "", "", ""),
            ("A", "A000", "A", "0"),
            ("Robert", "R163", "RBRT", "7172"),
            ("Ashcraft", "A261", "AXKRFT", "08732"),
            ("Thompson", "T512", "0MPSN", "26186"),
            ("Knight", "K523", "NFT", "4642"),
            ("Xavier", "X160", "SFR", "4837"),
            ("Xaver", "X160", "SFR", "4837"),
            ("x", "X000", "S", "48"),
            ("Wachs", "W200", "WXS", "348"),
            ("Breschnew", "B625", "BRSXN", "17863"),
            ("Müller-Lüdenscheidt", "M464", "MLRLTNSXT", "65752682"),
        ] {
            assert_eq!(
                (soundex(name), metaphone(name), cologne(name)),
                (sx.into(), mp.into(), kp.into()),
                "{name}"
            );
        }
    }

    #[test]
    fn spelling_variants_share_cologne_codes() {
        assert_eq!(cologne("MEIER"), cologne("MEYER"));
        assert_eq!(cologne("MUELLER"), cologne("MULLER"));
    }

    #[test]
    fn batch_matches_single_and_ignores_unknown_algo() {
        let names: Vec<String> = ["Maier", "Schmidt", "Łódź"].map(String::from).into();
        assert_eq!(
            batch_encode(&names, "metaphone"),
            names.iter().map(|n| metaphone(n)).collect::<Vec<_>>()
        );
        assert_eq!(batch_encode(&names, "nope"), ["", "", ""]);
    }
}
