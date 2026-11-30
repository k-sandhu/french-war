// Exhaust all balanced-sweep orbits for a block of four copies of R ranks.
// Each hand has 2*R cards. After one balanced sweep its consecutive pairs
// are weakly decreasing because the winner picks up high then low, and the
// other collected pairs are ties. Thus every periodic orbit has a start here.
use std::collections::HashMap;
use std::fs::File;
use std::io::{BufWriter, Write};
use std::sync::atomic::{AtomicUsize, Ordering};
use std::{env, thread};
#[derive(Clone, Copy, Default)]
struct Hand([u8; 10]);
fn gen(r: usize, at: usize, mut h: Hand, used: &mut [u8; 5], groups: &mut [Vec<Hand>]) {
    if at == 2 * r {
        let key = used[..r]
            .iter()
            .rev()
            .fold(0, |acc, &v| 5 * acc + v as usize);
        groups[key].push(h);
        return;
    }
    let max = if at % 2 == 0 { r as u8 } else { h.0[at - 1] };
    for rank in 1..=max {
        let i = usize::from(rank - 1);
        if used[i] == 4 {
            continue;
        }
        h.0[at] = rank;
        used[i] += 1;
        gen(r, at + 1, h, used, groups);
        used[i] -= 1;
    }
}
#[inline]
fn sweep<const H: usize>(h: &[Hand; 2]) -> Option<[Hand; 2]> {
    let mut next = [Hand::default(); 2];
    let mut len = [0; 2];
    let mut pending = 0;
    for j in 0..H {
        let (a, b) = (h[0].0[j], h[1].0[j]);
        if a == b {
            pending += 1;
            continue;
        }
        let w = usize::from(a < b);
        let end = len[w] + 2 * (1 + pending);
        if end > H {
            return None;
        }
        let out = &mut next[w].0;
        let mut pos = len[w];
        out[pos] = a.max(b);
        out[pos + 1] = a.min(b);
        pos += 2;
        for k in (j - pending..j).rev() {
            let tied = h[0].0[k];
            out[pos] = tied;
            out[pos + 1] = tied;
            pos += 2
        }
        len[w] = end;
        pending = 0;
    }
    if pending == 0 {
        Some(next)
    } else {
        None
    }
}
#[derive(Default)]
struct Totals {
    visits: Vec<u64>,
    cycles: u64,
    loops_example: Option<(usize, usize, [Hand; 2])>,
}
impl Totals {
    fn record(&mut self, k: usize) {
        if self.visits.len() <= k {
            self.visits.resize(k + 1, 0)
        }
        self.visits[k] += 1
    }
    fn add(&mut self, x: Self) {
        self.cycles += x.cycles;
        if self.loops_example.is_none() {
            self.loops_example = x.loops_example
        }
        if self.visits.len() < x.visits.len() {
            self.visits.resize(x.visits.len(), 0)
        }
        for (k, n) in x.visits.into_iter().enumerate() {
            self.visits[k] += n
        }
    }
}
fn check<const H: usize>(mut h: [Hand; 2], out: &mut Totals) -> usize {
    let mut k = 0;
    loop {
        if let Some(next) = sweep::<H>(&h) {
            h = next;
            k += 1
        } else {
            out.record(k);
            return k;
        }
        if k >= 20 {
            break;
        }
    }
    let mut seen = HashMap::new();
    loop {
        let key = (h[0].0, h[1].0);
        if let Some(start) = seen.insert(key, k) {
            out.cycles += 1;
            if out.loops_example.is_none() {
                out.loops_example = Some((start, k, h))
            }
            return usize::MAX;
        }
        if let Some(next) = sweep::<H>(&h) {
            h = next;
            k += 1
        } else {
            out.record(k);
            return k;
        }
    }
}
fn run<const H: usize>(threads: usize, files: Option<&str>) {
    let r = H / 2;
    let size = 5usize.pow(r as u32);
    let mut groups = vec![Vec::new(); size];
    gen(r, 0, Hand::default(), &mut [0; 5], &mut groups);
    // Group i and (size-1-i) contain complementary inventories totaling four/rank.
    let halves = groups.iter().map(Vec::len).sum::<usize>();
    let ordered: usize = (0..size)
        .map(|k| groups[k].len() * groups[size - 1 - k].len())
        .sum();
    let fixed = groups[size / 2].len();
    let task = AtomicUsize::new(0);
    let mut result = Totals::default();
    thread::scope(|scope| {
        let mut runs = Vec::new();
        for lane in 0..threads {
            let writer = files.map(|prefix| {
                BufWriter::new(File::create(format!("{prefix}_{lane}.txt")).unwrap())
            });
            let gr = &groups;
            let work = &task;
            runs.push(scope.spawn(move || {
                let mut writer = writer;
                let groups = gr;
                let task = work;
                let mut out = Totals::default();
                loop {
                    let k = task.fetch_add(1, Ordering::Relaxed);
                    let m = size - 1;
                    if k > m / 2 {
                        break;
                    }
                    let other = m - k;
                    for (i, &a) in groups[k].iter().enumerate() {
                        let bs = if k == other {
                            &groups[other][i..]
                        } else {
                            &groups[other][..]
                        };
                        for &b in bs {
                            let depth = check::<H>([a, b], &mut out);
                            if depth >= 4 {
                                if let Some(dst) = &mut writer {
                                    let encode = |h: Hand| {
                                        h.0[..H].iter().fold(0u64, |n, &x| n * 10 + x as u64)
                                    };
                                    writeln!(dst, "{} {} {}", encode(a), encode(b), depth).unwrap();
                                }
                            }
                        }
                    }
                }
                out
            }));
        }
        for worker in runs {
            result.add(worker.join().unwrap())
        }
    });
    let checked = result.visits.iter().sum::<u64>() + result.cycles;
    assert_eq!(2 * checked, ordered as u64 + fixed as u64);
    println!("ranks={r} width={H} hands={halves} ordered_deals={ordered} fixed_by_swap={fixed} tested={checked} ultimately_periodic={}",result.cycles);
    println!(
        "counts_by_completed_sweeps_until_first_failure {:?}",
        result.visits
    );
    if let Some((j, k, h)) = result.loops_example {
        println!(
            "cycle_example period_sweeps={} state={:?} {:?}",
            k - j,
            &h[0].0[..H],
            &h[1].0[..H]
        )
    }
}
fn main() {
    let args: Vec<_> = env::args().collect();
    let threads = args.get(2).map_or(4, |a| a.parse().unwrap());
    match args.get(1).map(String::as_str) {
        Some("4") => run::<8>(threads, args.get(3).map(String::as_str)),
        Some("5") => run::<10>(threads, args.get(3).map(String::as_str)),
        _ => panic!("use 4 or 5 ranks, optionally followed by the number of threads"),
    }
}
