#![forbid(unsafe_code)]

use std::collections::BTreeMap;

pub const UNILATERAL_MARKERS: &[&str] = &[
    "customer shall",
    "client shall",
    "user shall",
    "subscriber shall",
    "customer must",
    "client must",
    "user agrees",
    "customer agrees",
    "at customer's expense",
    "without notice",
    "without prior notice",
    "irrevocable",
    "perpetual",
    "waives all",
    "waives any",
];

pub const BILATERAL_MARKERS: &[&str] = &[
    "each party",
    "both parties",
    "either party",
    "mutually",
    "reciprocal",
    "mutual indemnification",
    "reasonable notice",
    "prior written notice",
    "capped at",
    "proportional",
];

pub const DISCRETION_MARKERS: &[&str] = &[
    "sole discretion",
    "sole and absolute discretion",
    "at its option",
    "in its opinion",
    "reserves the right",
    "at any time",
    "without cause",
    "for any reason",
];

pub const LIABILITY_SKEW_MARKERS: &[&str] = &[
    "indemnify and hold harmless",
    "without liability",
    "unlimited liability",
    "as-is",
    "as is",
    "no warranty",
    "disclaims all warranties",
    "not liable for any",
    "consequential damages",
];

#[derive(Debug, Clone, PartialEq)]
pub struct ContraScoreResult {
    pub unilateral_hits: usize,
    pub bilateral_hits: usize,
    pub discretion_hits: usize,
    pub liability_skew_hits: usize,
    pub obligation_hits: usize,
    pub asymmetry_score: f64,
    pub risk_grade: String,
}

#[derive(Debug, Clone, PartialEq)]
pub struct ZipfProfileResult {
    pub total_tokens: usize,
    pub unique_types: usize,
    pub type_token_ratio: f64,
    pub hapax_legomena: usize,
    pub hapax_ratio: f64,
    pub shannon_entropy: f64,
    pub zipf_alpha: f64,
    pub mandelbrot_b: f64,
    pub top_tokens: Vec<(String, usize)>,
}

pub fn round4(val: f64) -> f64 {
    if !val.is_finite() {
        return 0.0;
    }
    let rounded = (val * 10000.0).round() / 10000.0;
    if rounded == 0.0 {
        0.0
    } else {
        rounded
    }
}

fn normalize_ws_lower(text: &str) -> String {
    let mut out = String::with_capacity(text.len());
    let mut prev_space = true;
    for ch in text.chars() {
        if ch.is_whitespace() {
            if !prev_space {
                out.push(' ');
                prev_space = true;
            }
        } else {
            out.push(ch.to_ascii_lowercase());
            prev_space = false;
        }
    }
    if out.ends_with(' ') {
        out.pop();
    }
    out
}

fn count_markers(haystack: &str, markers: &[&str]) -> usize {
    markers.iter().map(|m| haystack.matches(m).count()).sum()
}

pub fn score_contra_proferentem(text: &str) -> ContraScoreResult {
    let norm = normalize_ws_lower(text);
    let unilateral_hits = count_markers(&norm, UNILATERAL_MARKERS);
    let bilateral_hits = count_markers(&norm, BILATERAL_MARKERS);
    let discretion_hits = count_markers(&norm, DISCRETION_MARKERS);
    let liability_skew_hits = count_markers(&norm, LIABILITY_SKEW_MARKERS);
    let obligation_hits = unilateral_hits;

    let total_signal = unilateral_hits + bilateral_hits + discretion_hits + liability_skew_hits;
    let asymmetry_score = if total_signal == 0 {
        0.0
    } else {
        let weighted = (unilateral_hits as f64)
            + 1.5 * (discretion_hits as f64)
            + 1.5 * (liability_skew_hits as f64);
        let raw = (weighted / (total_signal as f64 + 1.0)) * 100.0;
        round4(raw.min(100.0))
    };

    let risk_grade = if asymmetry_score >= 75.0 {
        "CRITICAL"
    } else if asymmetry_score >= 50.0 {
        "HIGH"
    } else if asymmetry_score >= 25.0 {
        "MODERATE"
    } else {
        "LOW"
    }
    .to_string();

    ContraScoreResult {
        unilateral_hits,
        bilateral_hits,
        discretion_hits,
        liability_skew_hits,
        obligation_hits,
        asymmetry_score,
        risk_grade,
    }
}

pub fn tokenize_ascii_lower(text: &str) -> Vec<String> {
    let mut tokens = Vec::new();
    let mut cur = String::new();
    for ch in text.chars() {
        if ch.is_ascii_alphanumeric() {
            cur.push(ch.to_ascii_lowercase());
        } else if !cur.is_empty() {
            tokens.push(std::mem::take(&mut cur));
        }
    }
    if !cur.is_empty() {
        tokens.push(cur);
    }
    tokens
}

pub fn profile_zipf_mandelbrot(text: &str) -> ZipfProfileResult {
    let tokens = tokenize_ascii_lower(text);
    let total_tokens = tokens.len();
    if total_tokens == 0 {
        return ZipfProfileResult {
            total_tokens: 0,
            unique_types: 0,
            type_token_ratio: 0.0,
            hapax_legomena: 0,
            hapax_ratio: 0.0,
            shannon_entropy: 0.0,
            zipf_alpha: 0.0,
            mandelbrot_b: 0.0,
            top_tokens: Vec::new(),
        };
    }

    let mut counts: BTreeMap<String, usize> = BTreeMap::new();
    for tok in tokens {
        *counts.entry(tok).or_insert(0) += 1;
    }

    let unique_types = counts.len();
    let type_token_ratio = round4(unique_types as f64 / total_tokens as f64);
    let hapax_legomena = counts.values().filter(|&&c| c == 1).count();
    let hapax_ratio = round4(hapax_legomena as f64 / unique_types as f64);

    let total_f = total_tokens as f64;
    let mut entropy = 0.0;
    for &cnt in counts.values() {
        let p = (cnt as f64) / total_f;
        if p > 0.0 {
            entropy -= p * p.log2();
        }
    }
    let shannon_entropy = round4(entropy);

    let mut sorted: Vec<(String, usize)> = counts.into_iter().collect();
    sorted.sort_by(|a, b| b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0)));

    let k = sorted.len().min(50);
    let zipf_alpha = if k < 2 {
        0.0
    } else {
        let mut sum_x = 0.0;
        let mut sum_y = 0.0;
        let mut sum_xx = 0.0;
        let mut sum_xy = 0.0;
        for (idx, (_, cnt)) in sorted.iter().take(k).enumerate() {
            let x = ((idx + 1) as f64).ln();
            let y = (*cnt as f64).ln();
            sum_x += x;
            sum_y += y;
            sum_xx += x * x;
            sum_xy += x * y;
        }
        let kf = k as f64;
        let denom = kf * sum_xx - sum_x * sum_x;
        if denom.abs() < 1e-12 {
            0.0
        } else {
            let slope = (kf * sum_xy - sum_x * sum_y) / denom;
            round4((-slope).max(0.0))
        }
    };

    let mandelbrot_b = round4((1.0 - type_token_ratio).max(0.0) * 2.5);
    let top_tokens = sorted.into_iter().take(10).collect();

    ZipfProfileResult {
        total_tokens,
        unique_types,
        type_token_ratio,
        hapax_legomena,
        hapax_ratio,
        shannon_entropy,
        zipf_alpha,
        mandelbrot_b,
        top_tokens,
    }
}

fn escape_json_str(s: &str) -> String {
    let mut out = String::with_capacity(s.len() + 2);
    out.push('"');
    for ch in s.chars() {
        match ch {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if (c as u32) < 0x20 => {
                out.push_str(&format!("\\u{:04x}", c as u32));
            }
            c => out.push(c),
        }
    }
    out.push('"');
    out
}

impl ContraScoreResult {
    pub fn to_json(&self) -> String {
        format!(
            concat!(
                "{{",
                "\"unilateral_hits\":{},",
                "\"bilateral_hits\":{},",
                "\"discretion_hits\":{},",
                "\"liability_skew_hits\":{},",
                "\"obligation_hits\":{},",
                "\"asymmetry_score\":{:.4},",
                "\"risk_grade\":{}",
                "}}"
            ),
            self.unilateral_hits,
            self.bilateral_hits,
            self.discretion_hits,
            self.liability_skew_hits,
            self.obligation_hits,
            self.asymmetry_score,
            escape_json_str(&self.risk_grade),
        )
    }
}

impl ZipfProfileResult {
    pub fn to_json(&self) -> String {
        let top: Vec<String> = self
            .top_tokens
            .iter()
            .map(|(tok, cnt)| format!("[{},{}]", escape_json_str(tok), cnt))
            .collect();
        format!(
            concat!(
                "{{",
                "\"total_tokens\":{},",
                "\"unique_types\":{},",
                "\"type_token_ratio\":{:.4},",
                "\"hapax_legomena\":{},",
                "\"hapax_ratio\":{:.4},",
                "\"shannon_entropy\":{:.4},",
                "\"zipf_alpha\":{:.4},",
                "\"mandelbrot_b\":{:.4},",
                "\"top_tokens\":[{}]",
                "}}"
            ),
            self.total_tokens,
            self.unique_types,
            self.type_token_ratio,
            self.hapax_legomena,
            self.hapax_ratio,
            self.shannon_entropy,
            self.zipf_alpha,
            self.mandelbrot_b,
            top.join(","),
        )
    }
}

pub fn hex_encode(bytes: &[u8]) -> String {
    const HEX: &[u8; 16] = b"0123456789abcdef";
    let mut out = String::with_capacity(bytes.len() * 2);
    for &b in bytes {
        out.push(HEX[(b >> 4) as usize] as char);
        out.push(HEX[(b & 0x0f) as usize] as char);
    }
    out
}

pub fn hex_decode(s: &str) -> Result<Vec<u8>, String> {
    let trimmed = s.trim();
    if trimmed.len() % 2 != 0 {
        return Err("odd hex length".to_string());
    }
    let bytes = trimmed.as_bytes();
    let mut out = Vec::with_capacity(bytes.len() / 2);
    for pair in bytes.chunks_exact(2) {
        let hi = hex_nibble(pair[0])?;
        let lo = hex_nibble(pair[1])?;
        out.push((hi << 4) | lo);
    }
    Ok(out)
}

fn hex_nibble(b: u8) -> Result<u8, String> {
    match b {
        b'0'..=b'9' => Ok(b - b'0'),
        b'a'..=b'f' => Ok(b - b'a' + 10),
        b'A'..=b'F' => Ok(b - b'A' + 10),
        _ => Err(format!("invalid hex byte: {}", b)),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_contra_empty_and_skewed() {
        let empty = score_contra_proferentem("");
        assert_eq!(empty.asymmetry_score, 0.0);
        assert_eq!(empty.risk_grade, "LOW");

        let skewed = score_contra_proferentem(
            "Customer shall indemnify and hold harmless Provider. Provider may terminate at any time in its sole discretion without notice and without liability.",
        );
        assert!(skewed.unilateral_hits >= 1);
        assert!(skewed.discretion_hits >= 2);
        assert!(skewed.liability_skew_hits >= 2);
        assert!(skewed.asymmetry_score >= 50.0);
    }

    #[test]
    fn test_zipf_profile_basic() {
        let res = profile_zipf_mandelbrot("the quick brown fox jumps over the lazy dog the fox");
        assert_eq!(res.total_tokens, 11);
        assert_eq!(res.unique_types, 8);
        assert_eq!(res.top_tokens[0], ("the".to_string(), 3));
        assert!(res.shannon_entropy > 2.0);
    }

    #[test]
    fn test_hex_roundtrip() {
        let sample = b"hello\nworld\tcontra-lex";
        let enc = hex_encode(sample);
        let dec = hex_decode(&enc).expect("hex decode");
        assert_eq!(dec, sample);
    }
}
