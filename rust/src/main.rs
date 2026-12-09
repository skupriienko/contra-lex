#![forbid(unsafe_code)]

use std::env;
use std::io::{self, BufRead, Write};

use contra_lex_core::{
    hex_decode, hex_encode, profile_zipf_mandelbrot, score_contra_proferentem,
};

fn handle_line(line: &str) -> String {
    let trimmed = line.trim();
    if trimmed.is_empty() {
        return format!("ERR:{}", hex_encode(b"empty request"));
    }
    let Some((op, hex_payload)) = trimmed.split_once(':') else {
        return format!("ERR:{}", hex_encode(b"missing op:hex separator"));
    };
    let raw = match hex_decode(hex_payload) {
        Ok(b) => b,
        Err(err) => return format!("ERR:{}", hex_encode(err.as_bytes())),
    };
    let text = match String::from_utf8(raw) {
        Ok(s) => s,
        Err(_) => return format!("ERR:{}", hex_encode(b"invalid utf-8 payload")),
    };
    match op {
        "contra_score" => {
            let res = score_contra_proferentem(&text);
            format!("OK:{}", hex_encode(res.to_json().as_bytes()))
        }
        "zipf_profile" => {
            let res = profile_zipf_mandelbrot(&text);
            format!("OK:{}", hex_encode(res.to_json().as_bytes()))
        }
        _ => format!("ERR:{}", hex_encode(b"unknown op")),
    }
}

fn main() {
    let args: Vec<String> = env::args().collect();
    if !args.iter().any(|a| a == "--worker") {
        eprintln!("Usage: contra-lex-worker --worker");
        std::process::exit(2);
    }

    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    for line_res in stdin.lock().lines() {
        match line_res {
            Ok(line) => {
                let resp = handle_line(&line);
                if writeln!(out, "{resp}").is_err() || out.flush().is_err() {
                    break;
                }
            }
            Err(_) => break,
        }
    }
}
