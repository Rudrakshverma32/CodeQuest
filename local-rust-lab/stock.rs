#[derive(Default, Debug, PartialEq)]
struct Audit {
    stock: i32,
    accepted: usize,
    rejected: usize,
    invalid: usize,
}

fn change(row: &str) -> Option<i32> {
    let (verb, digits) = row.split_once(':')?;
    if !digits.bytes().all(|b| b.is_ascii_digit()) {
        return None;
    }
    let n: i32 = digits.parse().ok()?;
    if !(1..=99).contains(&n) {
        return None;
    }
    match verb {
        "IN" => Some(n),
        "OUT" => Some(-n),
        _ => None,
    }
}

fn audit(batch: &str) -> Audit {
    let mut a = Audit {
        stock: 50,
        ..Audit::default()
    };
    for row in batch.split(',') {
        match change(row) {
            None => a.invalid += 1,
            Some(d) if (0..=100).contains(&(a.stock + d)) => {
                a.stock += d;
                a.accepted += 1;
            }
            Some(_) => a.rejected += 1,
        }
    }
    a
}

fn main() {
    for line in std::io::stdin().lines() {
        let line = line.expect("Could not read the batch");
        let a = audit(line.trim());
        println!("{} {} {} {}", a.stock, a.accepted, a.rejected, a.invalid);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn grammar() {
        assert_eq!(change("IN:003"), Some(3));
        assert_eq!(change("OUT:99"), Some(-99));
        for row in [
            "IN:+2",
            "IN:",
            "OUT:0",
            "IN:100",
            "X:4",
            "IN:1:1",
            "IN:猫",
            "IN:9999999999999999",
        ] {
            assert_eq!(change(row), None, "{row}");
        }
    }
    #[test]
    fn rejection_preserves_state() {
        assert_eq!(
            audit("OUT:50,OUT:1,IN:02"),
            Audit {
                stock: 2,
                accepted: 2,
                rejected: 1,
                invalid: 0
            }
        );
        assert_eq!(
            audit("IN:50,IN:1,OUT:99"),
            Audit {
                stock: 1,
                accepted: 2,
                rejected: 1,
                invalid: 0
            }
        );
    }
    #[test]
    fn accounting() {
        for a in ["IN:50", "OUT:50", "IN:99", "OUT:99", "bad", ""] {
            for b in ["IN:1", "OUT:1", "OUT:0", ""] {
                let r = audit(&format!("{a},{b}"));
                assert!((0..=100).contains(&r.stock));
                assert_eq!(r.accepted + r.rejected + r.invalid, 2);
            }
        }
    }
}
