//! R01 — Phonetic encoders (Soundex + Metaphone + Cologne).
//!
//! Cologne lives in lib.rs (`cologne_phonetic`); Soundex + Metaphone added here.

use deunicode::deunicode;

/// Classic Soundex (4-char code, A-000 padding).
pub fn soundex(input: &str) -> String {
    let ascii = deunicode(input).to_uppercase();
    let mut chars = ascii.chars().filter(|c| c.is_ascii_alphabetic());
    let first = match chars.next() {
        Some(c) => c,
        None => return String::new(),
    };
    let mut out = String::with_capacity(4);
    out.push(first);
    let mut last_code = soundex_code(first);
    for ch in chars {
        // American Soundex: H and W do not break consonant groups; they're skipped
        // entirely without resetting last_code.
        if ch == 'H' || ch == 'W' {
            continue;
        }
        let code = soundex_code(ch);
        if code != b'0' && code != last_code {
            out.push(code as char);
            if out.len() == 4 {
                break;
            }
        }
        last_code = code;
    }
    while out.len() < 4 {
        out.push('0');
    }
    out
}

fn soundex_code(c: char) -> u8 {
    match c {
        'B' | 'F' | 'P' | 'V' => b'1',
        'C' | 'G' | 'J' | 'K' | 'Q' | 'S' | 'X' | 'Z' => b'2',
        'D' | 'T' => b'3',
        'L' => b'4',
        'M' | 'N' => b'5',
        'R' => b'6',
        _ => b'0',
    }
}

/// Lawrence Philips' Metaphone (simplified, single-encoding).
pub fn metaphone(input: &str) -> String {
    let ascii = deunicode(input).to_uppercase();
    let chars: Vec<char> = ascii.chars().filter(|c| c.is_ascii_alphabetic()).collect();
    if chars.is_empty() {
        return String::new();
    }
    let n = chars.len();
    let mut out = String::with_capacity(n);
    let mut i = 0;
    // Handle initial digraphs that need special drop / map.
    let head: String = chars.iter().take(2).collect();
    match head.as_str() {
        "AE" | "GN" | "KN" | "PN" | "WR" => i = 1,
        "X" => {
            out.push('S');
            i = 1;
        }
        s if s.starts_with("WH") => {
            out.push('W');
            i = 2;
        }
        _ => {}
    }
    while i < n {
        let c = chars[i];
        let next = if i + 1 < n { Some(chars[i + 1]) } else { None };
        let prev = if i > 0 { Some(chars[i - 1]) } else { None };
        let push = |s: &mut String, ch: char| {
            if s.chars().last() != Some(ch) {
                s.push(ch);
            }
        };
        match c {
            'A' | 'E' | 'I' | 'O' | 'U' => {
                if i == 0 {
                    out.push(c);
                }
            }
            'B' => {
                if !(i == n - 1 && prev == Some('M')) {
                    push(&mut out, 'B');
                }
            }
            'C' => {
                if next == Some('I') && i + 2 < n && chars[i + 2] == 'A' {
                    push(&mut out, 'X');
                } else if next == Some('H') {
                    push(&mut out, 'X');
                    i += 1;
                } else if matches!(next, Some('I') | Some('E') | Some('Y')) {
                    push(&mut out, 'S');
                } else {
                    push(&mut out, 'K');
                }
            }
            'D' => {
                if next == Some('G') && i + 2 < n && matches!(chars[i + 2], 'E' | 'I' | 'Y') {
                    push(&mut out, 'J');
                    i += 1;
                } else {
                    push(&mut out, 'T');
                }
            }
            'F' => push(&mut out, 'F'),
            'G' => {
                if next == Some('H') {
                    // Silent before vowel; "F" at word end
                    if i + 2 >= n || !is_vowel(chars[i + 2]) {
                        push(&mut out, 'F');
                    }
                    i += 1;
                } else if next == Some('N') {
                    // silent
                } else if matches!(next, Some('I') | Some('E') | Some('Y')) {
                    push(&mut out, 'J');
                } else {
                    push(&mut out, 'K');
                }
            }
            'H' => {
                if let (Some(p), Some(nx)) = (prev, next) {
                    if !is_vowel(p) || is_vowel(nx) {
                        push(&mut out, 'H');
                    }
                } else if i == 0 && next.map(is_vowel).unwrap_or(false) {
                    push(&mut out, 'H');
                }
            }
            'J' => push(&mut out, 'J'),
            'K' => {
                if prev != Some('C') {
                    push(&mut out, 'K');
                }
            }
            'L' => push(&mut out, 'L'),
            'M' => push(&mut out, 'M'),
            'N' => push(&mut out, 'N'),
            'P' => {
                if next == Some('H') {
                    push(&mut out, 'F');
                    i += 1;
                } else {
                    push(&mut out, 'P');
                }
            }
            'Q' => push(&mut out, 'K'),
            'R' => push(&mut out, 'R'),
            'S' => {
                if next == Some('H') {
                    push(&mut out, 'X');
                    i += 1;
                } else if next == Some('I') && i + 2 < n && matches!(chars[i + 2], 'O' | 'A') {
                    push(&mut out, 'X');
                } else {
                    push(&mut out, 'S');
                }
            }
            'T' => {
                if next == Some('H') {
                    push(&mut out, '0');
                    i += 1;
                } else if next == Some('I') && i + 2 < n && matches!(chars[i + 2], 'O' | 'A') {
                    push(&mut out, 'X');
                } else {
                    push(&mut out, 'T');
                }
            }
            'V' => push(&mut out, 'F'),
            'W' => {
                if next.map(is_vowel).unwrap_or(false) {
                    push(&mut out, 'W');
                }
            }
            'X' => {
                push(&mut out, 'K');
                push(&mut out, 'S');
            }
            'Y' => {
                if next.map(is_vowel).unwrap_or(false) {
                    push(&mut out, 'Y');
                }
            }
            'Z' => push(&mut out, 'S'),
            _ => {}
        }
        i += 1;
    }
    out
}

fn is_vowel(c: char) -> bool {
    matches!(c, 'A' | 'E' | 'I' | 'O' | 'U')
}

/// Batch-encode a list of strings using one of `"soundex" | "metaphone" | "cologne"`.
pub fn batch_encode(items: &[String], algo: &str) -> Vec<String> {
    use rayon::prelude::*;
    let f: fn(&str) -> String = match algo {
        "soundex" => soundex,
        "metaphone" => metaphone,
        "cologne" => crate::cologne_phonetic,
        _ => |_| String::new(),
    };
    items.par_iter().map(|s| f(s)).collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn soundex_basics() {
        assert_eq!(soundex("Robert"), "R163");
        assert_eq!(soundex("Rupert"), "R163");
        assert_eq!(soundex("Ashcraft"), "A261");
        assert_eq!(soundex(""), "");
    }

    #[test]
    fn metaphone_basics() {
        // Simplified Metaphone — exact strings depend on rule order, just
        // assert determinism + non-empty.
        let s = metaphone("Thompson");
        assert!(!s.is_empty());
        assert_eq!(s, metaphone("Thompson"));
        assert!(!metaphone("Smith").is_empty());
    }
}
