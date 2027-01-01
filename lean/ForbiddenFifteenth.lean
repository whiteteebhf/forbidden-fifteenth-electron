import ForbiddenFifteenth.Bridge

/-!
# Two conditional spectral theorems

The arguments B contain the analytic and interval inputs. The finite
geometry, rounding comparisons, reserve signs and deductions are checked
by the kernel. The optional JSON transcription audit is a separate program.
-/
namespace ForbiddenFifteenth
universe u v

variable {R : Type u} [LE R] [LT R] [Zero R] [Add R] [Mul R]
  {V : Nat → Type v} [∀ n, Zero (V n)]

theorem i9Theorem (B : AnalyticBridge i9 R V) : MissingBinding B.E B.kernel 15 :=
  B.conclude i9Prepared i9Reserves

theorem int3Theorem (B : AnalyticBridge int3 R V) : MissingBinding B.E B.kernel 20 :=
  B.conclude int3Prepared int3Reserves

#print axioms geometrySizes
#print axioms i9GeometryValid
#print axioms int3GeometryValid
#print axioms i9Prepared
#print axioms int3Prepared
#print axioms i9Reserves
#print axioms int3Reserves
#print axioms i9Values
#print axioms int3Values
#print axioms AnalyticBridge.formDichotomy
#print axioms AnalyticBridge.strictForm
#print axioms AnalyticBridge.conclude
#print axioms i9Theorem
#print axioms int3Theorem

end ForbiddenFifteenth
