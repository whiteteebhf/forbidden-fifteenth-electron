/-!
# Inputs to the finite certificates

Coordinates follow the zero-based site order in the paper. All energies in a
ledger are **signed integer numerators** in units of 1/scale Hartree, after
the common energy shift. The single-electron entry multiplies 1/T.
The lower bound before the switch is the minimum over the localized cases
and hole rows for N. CheckInputs.lean can compare these data with the JSON.
-/

namespace ForbiddenFifteenth

structure Point where
  x : Int
  y : Int
  z : Int

def Point.distSq (p q : Point) : Int :=
  (p.x - q.x)^2 + (p.y - q.y)^2 + (p.z - q.z)^2

structure Geometry where
  sites : List Point
  minSq : Int
  spacing10 : Int  -- ten times the spacing lower bound
  radius : Int     -- nuclear radius bound
  siteR : Int      -- outer radius of a localization ball
  trialR : Int     -- outer radius of a trial ball
  switchD : Int    -- beginning of the outer switch

def i9Geometry : Geometry where
  sites := [
    ⟨-93, 0, 0⟩, ⟨93, 0, 0⟩, ⟨-224, 136, 0⟩, ⟨224, 136, 0⟩,
    ⟨0, -235, 0⟩, ⟨-212, 53, 0⟩, ⟨212, 53, 0⟩, ⟨0, 69, 0⟩, ⟨0, -133, 0⟩]
  minSq := 7033
  spacing10 := 838
  radius := 263
  siteR := 38
  trialR := 41
  switchD := 11000

def int3Geometry : Geometry where
  sites := [
    ⟨0, -146, -13⟩, ⟨174, 9, 18⟩, ⟨-174, 9, 18⟩, ⟨331, -110, -35⟩,
    ⟨-331, -110, -35⟩, ⟨449, 4, -64⟩, ⟨-449, 4, -64⟩, ⟨145, -133, 0⟩,
    ⟨-145, -133, 0⟩, ⟨318, 33, -6⟩, ⟨-318, 33, -6⟩, ⟨0, 0, 0⟩]
  minSq := 21329
  spacing10 := 1460
  radius := 457
  siteR := 46
  trialR := 60
  switchD := 13000

/-- The common denominator of both affinity endpoints is 10^10. -/
def affinityLo : Int := 277510165
def affinityHi : Int := 277510710

/-- Use the base count N-2 so that all four indices use addition on Nat. -/
structure Ledger where
  geo : Geometry
  base : Nat
  scale : Int
  shellPermille : Int
  touchPermille : Int
  lowerEarly : Int  -- L at N-2
  upperPrev : Int   -- U at N-1
  lowerPrev : Int   -- L at N-1
  rawInner : Int    -- L at N before the outer switch
  upperNext : Int   -- U at N+1
  kCeil : Int       -- ceiling of scale * K, from the interval calculation
  switchCost : Int
  single : Int
  multiCost : Int

namespace Ledger

def missing (c : Ledger) : Nat := c.base + 2
def lowerInner (c : Ledger) : Int := c.rawInner - c.switchCost
def prior (c : Ledger) : Int := c.lowerEarly - c.upperPrev
def inner (c : Ledger) : Int := c.lowerInner - c.upperPrev
def pair (c : Ledger) : Int := c.lowerPrev - c.upperNext
def multi (c : Ledger) : Int := c.prior - c.multiCost

end Ledger

def i9 : Ledger where
  geo := i9Geometry
  base := 13
  scale := 1000000000000
  shellPermille := 8
  touchPermille := 170
  lowerEarly := -92325779448
  upperPrev := -102227570942
  lowerPrev := -102246234014
  rawInner := -102200412921
  upperNext := -102293125307
  kCeil := 993951409893041
  switchCost := 10196
  single := 344360554309
  multiCost := 5935116023

def int3 : Ledger where
  geo := int3Geometry
  base := 18
  scale := 1000000000
  shellPermille := 0
  touchPermille := 140
  lowerEarly := -123029484
  upperPrev := -131728455
  lowerPrev := -131775072
  rawInner := -131637556
  upperNext := -131866517
  kCeil := 1323623612458
  switchCost := 8
  single := 564415097
  multiCost := 6978498

end ForbiddenFifteenth
