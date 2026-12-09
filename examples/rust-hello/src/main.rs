// Минимальный HTTP-сервис для проверки образа secured-runtime/static:
// статический бинарь (musl), без шелла в образе, проверка здоровья самим бинарём.
// Только стандартная библиотека: пример не тянет зависимостей.
use std::env;
use std::fs;
use std::io::{Read, Write};
use std::net::{TcpListener, TcpStream};
use std::process::exit;
use std::thread;
use std::time::Duration;

fn main() {
    let addr = env::var("ADDR").unwrap_or_else(|_| ":8080".to_string());
    let addr = if addr.starts_with(':') { format!("0.0.0.0{addr}") } else { addr };

    // В образе нет ни шелла, ни curl, поэтому HEALTHCHECK вызывает сам бинарь.
    if env::args().any(|a| a == "-healthcheck") {
        exit(probe(&addr.replace("0.0.0.0", "127.0.0.1")));
    }

    let listener = TcpListener::bind(&addr).unwrap_or_else(|e| {
        eprintln!("bind {addr}: {e}");
        exit(1);
    });
    eprintln!("listening on {addr}");
    for stream in listener.incoming().flatten() {
        thread::spawn(move || handle(stream));
    }
}

fn handle(mut stream: TcpStream) {
    let _ = stream.set_read_timeout(Some(Duration::from_secs(5)));
    let _ = stream.set_write_timeout(Some(Duration::from_secs(5)));
    let mut buf = [0u8; 2048];
    let n = stream.read(&mut buf).unwrap_or(0);
    let req = String::from_utf8_lossy(&buf[..n]);
    let path = req.split_whitespace().nth(1).unwrap_or("");

    let (status, body) = match path {
        "/healthz" => ("200 OK", "ok\n".to_string()),
        "/" => ("200 OK", format!("hello from secured-runtime/static (uid={})\n", uid())),
        _ => ("404 Not Found", "not found\n".to_string()),
    };
    let resp = format!(
        "HTTP/1.1 {status}\r\nContent-Type: text/plain; charset=utf-8\r\nContent-Length: {}\r\nConnection: close\r\n\r\n{body}",
        body.len()
    );
    let _ = stream.write_all(resp.as_bytes());
}

// Без libc: реальный uid берём из /proc.
fn uid() -> String {
    fs::read_to_string("/proc/self/status")
        .ok()
        .and_then(|s| {
            s.lines()
                .find(|l| l.starts_with("Uid:"))
                .and_then(|l| l.split_whitespace().nth(1).map(str::to_string))
        })
        .unwrap_or_else(|| "?".to_string())
}

fn probe(addr: &str) -> i32 {
    let Ok(mut s) = TcpStream::connect_timeout(
        &match addr.parse() {
            Ok(a) => a,
            Err(_) => return 1,
        },
        Duration::from_secs(2),
    ) else {
        return 1;
    };
    let _ = s.set_read_timeout(Some(Duration::from_secs(2)));
    if s.write_all(b"GET /healthz HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n").is_err() {
        return 1;
    }
    let mut out = String::new();
    let _ = s.read_to_string(&mut out);
    if out.starts_with("HTTP/1.1 200") { 0 } else { 1 }
}
