import ForbiddenFifteenth.Data
import Lean.Data.Json

/-!
# Read-only transcription audit

Run with `lake env lean --run CheckInputs.lean` after `lake build`.
This program reads the two Arb ledgers. No theorem imports the program,
and no result from the JSON parser or runtime is trusted by the kernel.
-/

open ForbiddenFifteenth Lean

private def expect (label : String) (doc : Json) (name : String) (value : Int) :
    Except String Unit := do
  let actual ← (← doc.getObjVal? name).getInt?
  unless actual == value do
    throw s!"{label}.{name} = {actual}, expected {value}"

private def choose (n k : Nat) : Nat := Id.run do
  let mut result := 1
  for j in [0:k] do
    result := result * (n - j) / (j + 1)
  return result

/-- Check the discrete keys, exhaust the allowed counts, and witness every minimum. -/
private def scan (c : Ledger) (doc : Json) (holes : Bool) : Except String Nat := do
  let m := c.geo.sites.length
  let name := if holes then "holes" else "cases"
  let columns := if holes then 3 else 5
  let rows ← (← doc.getObjVal? name).getArr?
  let targets := #[c.lowerEarly, c.lowerPrev, c.rawInner]
  let argmin ← (← doc.getObjVal? "summary").getObjVal? "minimizing_occupations"
  let mut seen : Std.HashSet (Nat × Nat × Nat × String) := {}
  let mut found := #[false, false, false]
  let mut counts : Array Nat := #[0, 0, 0]
  for row in rows do
    let a ← row.getArr?
    unless a.size == columns do throw s!"{name} column count"
    let k ← a[0]!.getNat?
    let n := m + k
    unless c.base ≤ n && n ≤ c.missing do throw s!"{name} electron count {n}"
    let index := n - c.base
    let t ← a[1]!.getNat?
    let near ← if holes then pure 0 else a[2]!.getNat?
    let occ ← if holes then pure "" else a[3]!.getStr?
    let lower ← a[columns - 1]!.getInt?
    let key := (k, t, near, occ)
    if seen.contains key then throw s!"duplicate {name} key {key}"
    seen := seen.insert key
    if holes then
      unless 1 ≤ t && t ≤ m do throw s!"invalid number of empty sites {t}"
    else
      unless near < 2 && (t > 0 || near == 0) do throw s!"invalid near flag {key}"
      let digits := occ.toList
      unless digits.length == m && digits.all (fun d => d.isDigit && d != '0') do
        throw s!"invalid occupancy {occ}"
      let inside := digits.foldl (fun s d => s + (d.toNat - '0'.toNat)) 0
      unless inside + t == n do throw s!"inconsistent electron count {key}"
    if lower < targets[index]! then throw s!"{name} row {key} below certified minimum"
    if !holes && lower == targets[index]! then
      let expected ← (← argmin.getObjVal? (toString n)).getStr?
      if occ == expected then found := found.set! index true
    counts := counts.set! index (counts[index]! + 1)
  for i in [0:3] do
    let k := c.base + i - m
    let expected := if holes then m else choose (m+k-1) k + 2 * choose (m+k-1) (k-1)
    unless counts[i]! == expected do throw s!"wrong {name} count at k = {k}"
  unless holes do
    unless found.all id do throw "an announced minimum has no matching case"
    unless counts == (← doc.getObjValAs? (Array Nat) "counts_by_k") do
      throw "mismatch with counts_by_k"
  return rows.size

private def compareLedger (c : Ledger) (doc : Json) : Except String (Nat × Nat) := do
  expect "ledger" doc "protons" c.geo.sites.length
  expect "ledger" doc "missing" c.missing
  expect "ledger" doc "scale" c.scale
  let points ← doc.getObjValAs? (List (List Int)) "points"
  unless points == c.geo.sites.map (fun p => [p.x, p.y, p.z]) do
    throw "different proton coordinates or site order"
  let scalars ← doc.getObjVal? "scalars"
  expect "scalars" scalars "minimum_distance_squared" c.geo.minSq
  let outer ← doc.getObjVal? "outer"
  expect "outer" outer "D" c.geo.switchD
  expect "outer" outer "K_ceiling_units" c.kCeil
  expect "outer" outer "inner_cost" c.switchCost
  expect "outer" outer "single" c.single
  expect "outer" outer "multiple_cost" c.multiCost
  let summary ← doc.getObjVal? "summary"
  expect "summary" summary "lower_N_minus_2" c.lowerEarly
  expect "summary" summary "lower_N_minus_1" c.lowerPrev
  expect "summary" summary "inner_lower_N" c.lowerInner
  expect "summary" summary "upper_N_minus_1" c.upperPrev
  expect "summary" summary "upper_N_plus_1" c.upperNext
  let reserves ← summary.getObjVal? "reserves"
  expect "reserves" reserves "prior" c.prior
  expect "reserves" reserves "inner" c.inner
  expect "reserves" reserves "pair" c.pair
  expect "reserves" reserves "single_coefficient" c.single
  expect "reserves" reserves "multiple" c.multi
  return (← scan c doc false, ← scan c doc true)

def main : IO Unit := do
  for (label, c) in [("I9", i9), ("Int3", int3)] do
    let path := s!"../verifiers/arb/data/cert_{label}.json"
    let doc ← IO.ofExcept (Json.parse (← IO.FS.readFile path))
    let (cases, holes) ← IO.ofExcept (compareLedger c doc)
    IO.println s!"{label} PASS: {c.geo.sites.length} sites, {cases} cases, {holes} hole rows, minima and reserves"
