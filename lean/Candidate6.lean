import Std

/- A finite relational presentation: P profiles, W size-k committees, S support sets.
   Good = JR. Edge includes the admissible ballot change and choice of support set.
   Empty correspondences are allowed internally, but not in Valid. -/
namespace Candidate6
universe u v z i
variable {P : Type u} {W : Type v} {S : Type z}
abbrev Rule (P : Type u) (W : Type v) := P → W → Prop
structure Problem (P : Type u) (W : Type v) (S : Type z) where
  good : P → W → Prop
  edge : P → P → S → Prop
  contains : S → W → Prop

def NonemptyRule (R : Rule P W) := ∀ p, ∃ w, R p w
def Below (R T : Rule P W) := ∀ p w, R p w → T p w
def Union (R T : Rule P W) : Rule P W := fun p w => R p w ∨ T p w

def Sound (D : Problem P W S) (R : Rule P W) : Prop :=
  (∀ p w, R p w → D.good p w) ∧
  (∀ p q s, D.edge p q s → (∃ w, R p w ∧ D.contains s w) →
    ∃ w, R q w ∧ D.contains s w) ∧
  (∀ p q s, D.edge p q s → (∀ w, R p w → D.contains s w) →
    ∀ w, R q w → D.contains s w)
def Valid (D : Problem P W S) (R : Rule P W) := NonemptyRule R ∧ Sound D R

theorem sound_union (D : Problem P W S) {R T : Rule P W}
    (hR : Sound D R) (hT : Sound D T) : Sound D (Union R T) := by
  refine ⟨?_, ?_, ?_⟩
  · intro p w h; cases h with
    | inl h => exact hR.1 p w h
    | inr h => exact hT.1 p w h
  · intro p q s e ⟨w, h, c⟩
    cases h with
    | inl h =>
      obtain ⟨v, hv, cv⟩ := hR.2.1 p q s e ⟨w,h,c⟩
      exact ⟨v, Or.inl hv, cv⟩
    | inr h =>
      obtain ⟨v, hv, cv⟩ := hT.2.1 p q s e ⟨w,h,c⟩
      exact ⟨v, Or.inr hv, cv⟩
  · intro p q s e all w hw
    cases hw with
    | inl hw => exact hR.2.2 p q s e (fun v hv => all v (Or.inl hv)) w hw
    | inr hw => exact hT.2.2 p q s e (fun v hv => all v (Or.inr hv)) w hw

theorem valid_union (D : Problem P W S) {R T : Rule P W}
    (hR : Valid D R) (hT : Valid D T) : Valid D (Union R T) := by
  exact ⟨fun p => (hR.1 p).imp (fun _ h => Or.inl h), sound_union D hR.2 hT.2⟩

def BigUnion {I : Type i} (F : I → Rule P W) : Rule P W := fun p w => ∃ i, F i p w

theorem sound_bigUnion (D : Problem P W S) {I : Type i} (F : I → Rule P W)
    (h : ∀ i, Sound D (F i)) : Sound D (BigUnion F) := by
  refine ⟨?_, ?_, ?_⟩
  · rintro p w ⟨i,hw⟩; exact (h i).1 p w hw
  · rintro p q s e ⟨w, ⟨i,hw⟩, c⟩
    obtain ⟨v,hv,cv⟩ := (h i).2.1 p q s e ⟨w,hw,c⟩
    exact ⟨v, ⟨i,hv⟩, cv⟩
  · rintro p q s e all w ⟨i,hw⟩
    exact (h i).2.2 p q s e (fun v hv => all v ⟨i,hv⟩) w hw

/- Keep both the outgoing SOME and incoming EVERY obligations. -/
def Keep (D : Problem P W S) (R : Rule P W) (p : P) (w : W) :=
  (∀ q s, D.edge p q s → D.contains s w → ∃ v, R q v ∧ D.contains s v) ∧
  (∀ q s, D.edge q p s → (∀ v, R q v → D.contains s v) → D.contains s w)
def Step (D : Problem P W S) (R : Rule P W) : Rule P W :=
  fun p w => R p w ∧ Keep D R p w

theorem step_mono (D : Problem P W S) {R T : Rule P W} (h : Below R T) :
    Below (Step D R) (Step D T) := by
  intro p w ⟨hw,hs,ha⟩
  refine ⟨h p w hw, ?_, ?_⟩
  · intro q s e c
    obtain ⟨v,hv,cv⟩ := hs q s e c
    exact ⟨v,h q v hv,cv⟩
  · intro q s e all
    exact ha q s e (fun v hv => all v (h q v hv))

theorem sound_survives (D : Problem P W S) {R T : Rule P W}
    (hR : Sound D R) (h : Below R T) : Below R (Step D T) := by
  intro p w hw
  refine ⟨h p w hw, ?_, ?_⟩
  · intro q s e c
    obtain ⟨v,hv,cv⟩ := hR.2.1 p q s e ⟨w,hw,c⟩
    exact ⟨v,h q v hv,cv⟩
  · intro q s e all
    exact hR.2.2 q p s e (fun v hv => all v (h q v hv)) w hw

theorem sound_of_fixed (D : Problem P W S) {R : Rule P W}
    (good : ∀ p w, R p w → D.good p w) (fixed : Below R (Step D R)) : Sound D R := by
  refine ⟨good, ?_, ?_⟩
  · rintro p q s e ⟨w,hw,c⟩
    exact (fixed p w hw).2.1 q s e c
  · intro p q s e all w hw
    exact (fixed q w hw).2.2 p s e all

/- Explicit finite lists avoid an external library or a hidden finiteness axiom. -/
def FromList (L : List (P × W)) : Rule P W := fun p w => (p,w) ∈ L
noncomputable def prune (D : Problem P W S) (L : List (P × W)) : List (P × W) :=
  L.filter (fun a => Classical.propDecidable (Keep D (FromList L) a.1 a.2) |>.decide)

theorem mem_prune (D : Problem P W S) (L : List (P × W)) (p : P) (w : W) :
    FromList (prune D L) p w ↔ Step D (FromList L) p w := by
  classical
  simp [FromList, prune, Step]

noncomputable def iterate (D : Problem P W S) : Nat → List (P × W) → List (P × W)
  | 0, L => L
  | t+1, L => iterate D t (prune D L)

theorem iterate_fixed (D : Problem P W S) (b : Nat) :
    ∀ L : List (P × W), L.length ≤ b →
      prune D (iterate D b L) = iterate D b L := by
  classical
  induction b with
  | zero =>
    intro L h
    have : L = [] := by cases L <;> simp_all
    subst L
    simp [iterate, prune]
  | succ b ih =>
    intro L h
    by_cases eq : prune D L = L
    · have same : ∀ t, iterate D t L = L := by
        intro t; induction t with
        | zero => rfl
        | succ t ht => simpa [iterate, eq] using ht
      rw [same]; exact eq
    · have le : (prune D L).length ≤ L.length := List.length_filter_le _ _
      have ne : (prune D L).length ≠ L.length := by
        intro he
        exact eq (List.Sublist.eq_of_length (List.filter_sublist) he)
      exact ih (prune D L) (by omega)

theorem iterate_preserves (D : Problem P W S) {R : Rule P W} (hR : Sound D R)
    (t : Nat) (L : List (P × W)) (h : Below R (FromList L)) :
    Below R (FromList (iterate D t L)) := by
  induction t generalizing L with
  | zero => exact h
  | succ t ih =>
    apply ih
    intro p w hw
    exact (mem_prune D L p w).mpr (sound_survives D hR h p w hw)

theorem iterate_good (D : Problem P W S) (t : Nat) (L : List (P × W))
    (h : ∀ p w, FromList L p w → D.good p w) :
    ∀ p w, FromList (iterate D t L) p w → D.good p w := by
  induction t generalizing L with
  | zero => exact h
  | succ t ih =>
    apply ih
    intro p w hw
    exact h p w ((mem_prune D L p w).mp hw).1

/- (c): exact largest-rule and existence certificates for any complete initial list. -/
theorem deletion_correct (D : Problem P W S) (L : List (P × W))
    (complete : ∀ p w, FromList L p w ↔ D.good p w) :
    let R := FromList (iterate D L.length L)
    Sound D R ∧ (∀ T, Sound D T → Below T R) ∧
      ((∃ T, Valid D T) ↔ NonemptyRule R) := by
  dsimp
  have good := iterate_good D L.length L (fun p w h => (complete p w).mp h)
  have fixed := iterate_fixed D L.length L (Nat.le_refl _)
  have sound : Sound D (FromList (iterate D L.length L)) := by
    apply sound_of_fixed D good
    intro p w hw
    apply (mem_prune D _ p w).mp
    rw [fixed]; exact hw
  have largest : ∀ T, Sound D T → Below T (FromList (iterate D L.length L)) := by
    intro T ht
    exact iterate_preserves D ht L.length L (fun p w hw => (complete p w).mpr (ht.1 p w hw))
  refine ⟨sound, largest, ?_⟩
  constructor
  · rintro ⟨T,ht⟩ p
    obtain ⟨w,hw⟩ := ht.1 p
    exact ⟨w,largest T ht.2 p w hw⟩
  · intro h; exact ⟨_,h,sound⟩

theorem empty_obstruction (D : Problem P W S) (L : List (P × W))
    (complete : ∀ p w, FromList L p w ↔ D.good p w)
    (p : P) (empty : ∀ w, ¬ FromList (iterate D L.length L) p w) :
    ¬ ∃ T, Valid D T := by
  intro h
  obtain ⟨w,hw⟩ := ((deletion_correct D L complete).2.2.mp h) p
  exact empty w hw

/- Signature automorphisms: all hypotheses are explicit structure fields. -/
structure Bij (A : Type u) where
  to : A → A
  back : A → A
  left : ∀ a, back (to a) = a
  right : ∀ a, to (back a) = a

def Bij.ident : Bij P := ⟨id,id,fun _ => rfl,fun _ => rfl⟩
def Bij.comp (g h : Bij P) : Bij P :=
  ⟨fun a => g.to (h.to a), fun a => h.back (g.back a),
   fun a => by simp [g.left,h.left], fun a => by simp [g.right,h.right]⟩
def Bij.inv (g : Bij P) : Bij P := ⟨g.back,g.to,g.right,g.left⟩

structure Rename (D : Problem P W S) where
  p : Bij P
  w : Bij W
  s : Bij S
  good : ∀ a b, D.good (p.to a) (w.to b) ↔ D.good a b
  edge : ∀ a b c, D.edge (p.to a) (p.to b) (s.to c) ↔ D.edge a b c
  contains : ∀ a b, D.contains (s.to a) (w.to b) ↔ D.contains a b

def Rename.ident (D : Problem P W S) : Rename D :=
  ⟨Bij.ident,Bij.ident,Bij.ident,fun _ _ => Iff.rfl,
   fun _ _ _ => Iff.rfl,fun _ _ => Iff.rfl⟩
def Rename.comp {D : Problem P W S} (g h : Rename D) : Rename D where
  p := g.p.comp h.p
  w := g.w.comp h.w
  s := g.s.comp h.s
  good a b := (g.good _ _).trans (h.good a b)
  edge a b c := (g.edge _ _ _).trans (h.edge a b c)
  contains a b := (g.contains _ _).trans (h.contains a b)
def Rename.inv {D : Problem P W S} (g : Rename D) : Rename D where
  p := g.p.inv
  w := g.w.inv
  s := g.s.inv
  good a b := by
    have h := g.good (g.p.back a) (g.w.back b)
    simpa [Bij.inv,g.p.right,g.w.right] using h.symm
  edge a b c := by
    have h := g.edge (g.p.back a) (g.p.back b) (g.s.back c)
    simpa [Bij.inv,g.p.right,g.s.right] using h.symm
  contains a b := by
    have h := g.contains (g.s.back a) (g.w.back b)
    simpa [Bij.inv,g.s.right,g.w.right] using h.symm

def Transport {D : Problem P W S} (g : Rename D) (R : Rule P W) : Rule P W :=
  fun p w => R (g.p.to p) (g.w.to w)

theorem transport_valid {D : Problem P W S} (g : Rename D) {R : Rule P W}
    (h : Valid D R) : Valid D (Transport g R) := by
  refine ⟨?_,?_,?_,?_⟩
  · intro p
    obtain ⟨w,hw⟩ := h.1 (g.p.to p)
    exact ⟨g.w.back w, by simpa [Transport,g.w.right] using hw⟩
  · intro p w hw; exact (g.good p w).mp (h.2.1 _ _ hw)
  · rintro p q s e ⟨w,hw,c⟩
    obtain ⟨v,hv,cv⟩ := h.2.2.1 _ _ _ ((g.edge p q s).mpr e)
      ⟨g.w.to w,hw,(g.contains s w).mpr c⟩
    refine ⟨g.w.back v,?_,?_⟩
    · simpa [Transport,g.w.right] using hv
    · apply (g.contains s (g.w.back v)).mp
      simpa [g.w.right] using cv
  · intro p q s e all w hw
    apply (g.contains s w).mp
    have all' : ∀ v, R (g.p.to p) v → D.contains (g.s.to s) v := by
      intro v hv
      have c := (g.contains s (g.w.back v)).mpr
        (all (g.w.back v) (by simpa [Transport,g.w.right] using hv))
      simpa [g.w.right] using c
    exact h.2.2.2 _ _ _ ((g.edge p q s).mpr e) all' (g.w.to w) hw

def Symmetrize (D : Problem P W S) (R : Rule P W) : Rule P W :=
  fun p w => ∃ g : Rename D, Transport g R p w

theorem symmetrize_valid (D : Problem P W S) {R : Rule P W} (h : Valid D R) :
    Valid D (Symmetrize D R) := by
  refine ⟨?_,sound_bigUnion D (fun g : Rename D => Transport g R)
    (fun g => (transport_valid g h).2)⟩
  intro p
  obtain ⟨w,hw⟩ := h.1 p
  exact ⟨w,Rename.ident D,hw⟩

theorem symmetrize_invariant (D : Problem P W S) (R : Rule P W) (h : Rename D)
    (p : P) (w : W) :
    Symmetrize D R (h.p.to p) (h.w.to w) ↔ Symmetrize D R p w := by
  constructor
  · rintro ⟨g,hg⟩; exact ⟨g.comp h,hg⟩
  · rintro ⟨g,hg⟩
    refine ⟨g.comp h.inv,?_⟩
    simpa [Transport,Rename.comp,Rename.inv,Bij.comp,Bij.inv,h.p.left,h.w.left] using hg

/- Concrete fixed-(n,m,k) definitions. All ballot subsets (including empty) allowed. -/
abbrev Ballot (m : Nat) := Fin m → Bool
abbrev Profile (n m : Nat) := Fin n → Ballot m
def card {m : Nat} (b : Ballot m) := ((List.finRange m).filter b).length
def Subset {m : Nat} (a b : Ballot m) := ∀ c, a c = true → b c = true
abbrev Committee (m k : Nat) := {b : Ballot m // card b = k}
def Has {m k : Nat} (s : Ballot m) (w : Committee m k) := Subset s w.val
def JR {n m k : Nat} (p : Profile n m) (w : Committee m k) :=
  ∀ H : Ballot n, n ≤ card H * k →
    (∃ c, ∀ i, H i = true → p i c = true) →
    ∃ i, H i = true ∧ ∃ c, p i c = true ∧ w.val c = true
inductive Version where | sf19 | book

def Edge (version : Version) {n m : Nat} (k : Nat)
    (p q : Profile n m) (s : Ballot m) :=
  (∃ c, s c = true) ∧ card s ≤ k ∧
  ∃ i, (match version with
    | .sf19 => ∀ c, s c = true → p i c = false
    | .book => True) ∧
    q = fun j c => if j = i then p j c || s c else p j c

def abcProblem (version : Version) (n m k : Nat) :
    Problem (Profile n m) (Committee m k) (Ballot m) :=
  ⟨JR,Edge version k,Has⟩

theorem abc_union (version : Version) (n m k : Nat)
    {R T : Rule (Profile n m) (Committee m k)}
    (hR : Valid (abcProblem version n m k) R)
    (hT : Valid (abcProblem version n m k) T) :
    Valid (abcProblem version n m k) (Union R T) := valid_union _ hR hT

theorem abc_deletion (version : Version) (n m k : Nat)
    (L : List (Profile n m × Committee m k))
    (complete : ∀ p w, FromList L p w ↔ JR p w) :
    let R := FromList (iterate (abcProblem version n m k) L.length L)
    Sound (abcProblem version n m k) R ∧
    (∀ T, Sound (abcProblem version n m k) T → Below T R) ∧
    ((∃ T, Valid (abcProblem version n m k) T) ↔ NonemptyRule R) :=
  deletion_correct _ L complete

/- Every bijection of the finite candidate/voter set preserves cardinality. -/
theorem card_reindex {m : Nat} (g : Bij (Fin m)) (b : Ballot m) :
    card (fun c => b (g.to c)) = card b := by
  have inj : ∀ {a b}, g.to a = g.to b → a = b := by
    intro a b h
    have := congrArg g.back h
    simpa [g.left] using this
  have nd : ((List.finRange m).map g.to).Nodup := by
    apply List.pairwise_map.mpr
    exact (List.nodup_finRange m).imp (fun h e => h (inj e))
  have perm : ((List.finRange m).map g.to).Perm (List.finRange m) := by
    apply (List.perm_ext_iff_of_nodup nd (List.nodup_finRange m)).mpr
    intro a
    constructor
    · intro _; exact List.mem_finRange a
    · intro _; exact List.mem_map.mpr ⟨g.back a,List.mem_finRange _,g.right a⟩
  simpa [card, ← List.countP_eq_length_filter, List.countP_map, Function.comp_def]
    using perm.countP_eq b

def reprofile {n m : Nat} (v : Bij (Fin n)) (c : Bij (Fin m))
    (p : Profile n m) : Profile n m := fun i a => p (v.to i) (c.to a)
def recommittee {m k : Nat} (c : Bij (Fin m)) (w : Committee m k) : Committee m k :=
  ⟨fun a => w.val (c.to a), (card_reindex c w.val).trans w.property⟩

theorem jr_reindex {n m k : Nat} (v : Bij (Fin n)) (c : Bij (Fin m))
    {p : Profile n m} {w : Committee m k} (h : JR p w) :
    JR (reprofile v c p) (recommittee c w) := by
  intro H large common
  let H' : Ballot n := fun i => H (v.back i)
  have size : card H' = card H := card_reindex v.inv H
  have large' : n ≤ card H' * k := by rw [size]; exact large
  obtain ⟨a,ha⟩ := common
  have common' : ∃ a, ∀ i, H' i = true → p i a = true := by
    refine ⟨c.to a, ?_⟩
    intro i hi
    simpa [reprofile,v.right] using ha (v.back i) hi
  obtain ⟨i,hi,a,hpa,hwa⟩ := h H' large' common'
  refine ⟨v.back i,hi,c.back a,?_,?_⟩
  · simpa [reprofile,v.right,c.right] using hpa
  · simpa [recommittee,c.right] using hwa

theorem edge_reindex {n m : Nat} (ver : Version) (k : Nat)
    (v : Bij (Fin n)) (c : Bij (Fin m)) {p q : Profile n m} {s : Ballot m}
    (h : Edge ver k p q s) :
    Edge ver k (reprofile v c p) (reprofile v c q) (fun a => s (c.to a)) := by
  obtain ⟨⟨a,ha⟩,size,i,disj,eq⟩ := h
  refine ⟨⟨c.back a,by simpa [c.right] using ha⟩,?_,v.back i,?_,?_⟩
  · simpa [card_reindex] using size
  · cases ver with
    | book => trivial
    | sf19 =>
      intro a ha
      simpa [reprofile,v.right] using disj (c.to a) ha
  · funext j a
    subst q
    by_cases hj : j = v.back i
    · subst j; simp [reprofile,v.right]
    · have hji : v.to j ≠ i := by
        intro e
        apply hj
        have := congrArg v.back e
        simpa [v.left] using this
      simp [reprofile,hj,hji]

@[simp] theorem reprofile_inverse {n m : Nat} (v : Bij (Fin n)) (c : Bij (Fin m))
    (p : Profile n m) : reprofile v.inv c.inv (reprofile v c p) = p := by
  funext i a
  simp [reprofile,Bij.inv,v.right,c.right]
@[simp] theorem recommittee_inverse {m k : Nat} (c : Bij (Fin m))
    (w : Committee m k) : recommittee c.inv (recommittee c w) = w := by
  apply Subtype.ext
  funext a
  simp [recommittee,Bij.inv,c.right]

def abcRename {n m k : Nat} (ver : Version) (v : Bij (Fin n)) (c : Bij (Fin m)) :
    Rename (abcProblem ver n m k) where
  p := ⟨reprofile v c, reprofile v.inv c.inv,
    fun p => by funext i a; simp [reprofile,Bij.inv,v.right,c.right],
    fun p => by funext i a; simp [reprofile,Bij.inv,v.left,c.left]⟩
  w := ⟨recommittee c,recommittee c.inv,
    fun w => by apply Subtype.ext; funext a; simp [recommittee,Bij.inv,c.right],
    fun w => by apply Subtype.ext; funext a; simp [recommittee,Bij.inv,c.left]⟩
  s := ⟨fun s a => s (c.to a),fun s a => s (c.back a),
    fun s => by funext a; simp [c.right],fun s => by funext a; simp [c.left]⟩
  good p w := by
    change JR (reprofile v c p) (recommittee c w) ↔ JR p w
    constructor
    · intro h
      have hh := jr_reindex v.inv c.inv h
      simpa only [reprofile_inverse,recommittee_inverse] using hh
    · exact jr_reindex v c
  edge p q s := by
    change Edge ver k (reprofile v c p) (reprofile v c q) (fun a => s (c.to a)) ↔ _
    constructor
    · intro h
      have hh := edge_reindex ver k v.inv c.inv h
      rw [reprofile_inverse, reprofile_inverse] at hh
      simpa only [Bij.inv,c.right,abcProblem] using hh
    · exact edge_reindex ver k v c
  contains s w := by
    change (∀ a, s (c.to a) = true → w.val (c.to a) = true) ↔ _
    constructor
    · intro h a ha
      have hh := h (c.back a)
      have hh' : s a = true → w.val a = true := by simpa [c.right] using hh
      exact hh' ha
    · intro h a ha; exact h _ ha

/- (b) instantiated for arbitrary voter and candidate bijections. -/
theorem abc_symmetry (ver : Version) (n m k : Nat)
    {R : Rule (Profile n m) (Committee m k)}
    (h : Valid (abcProblem ver n m k) R) :
    ∃ T, Valid (abcProblem ver n m k) T ∧
      ∀ (v : Bij (Fin n)) (c : Bij (Fin m)) p w,
        T (reprofile v c p) (recommittee c w) ↔ T p w := by
  refine ⟨Symmetrize _ R,symmetrize_valid _ h,?_⟩
  intro v c p w
  exact symmetrize_invariant _ R (abcRename ver v c) p w

/- Explicit exhaustive finite enumeration, independent of the C++ program. -/
def enumFun {A : Type} (values : List A) : (t : Nat) → List (Fin t → A)
  | 0 => [Fin.elim0]
  | t+1 => values.flatMap (fun a => (enumFun values t).map (Fin.cases a))

theorem mem_enumFun {A : Type} (values : List A) (all : ∀ a, a ∈ values)
    (t : Nat) (f : Fin t → A) : f ∈ enumFun values t := by
  induction t with
  | zero =>
    have eq : f = Fin.elim0 := by funext i; exact Fin.elim0 i
    simp [enumFun,eq]
  | succ t ih =>
    apply List.mem_flatMap.mpr
    refine ⟨f 0,all _,List.mem_map.mpr ⟨fun i => f i.succ,ih _,?_⟩⟩
    funext i
    exact Fin.cases rfl (fun _ => rfl) i

def allBallots (m : Nat) : List (Ballot m) := enumFun [false,true] m
theorem mem_allBallots {m : Nat} (b : Ballot m) : b ∈ allBallots m :=
  mem_enumFun _ (fun a => by cases a <;> simp) m b

def allProfiles (n m : Nat) : List (Profile n m) := enumFun (allBallots m) n
theorem mem_allProfiles {n m : Nat} (p : Profile n m) : p ∈ allProfiles n m :=
  mem_enumFun _ mem_allBallots n p

noncomputable def allCommittees (m k : Nat) : List (Committee m k) := by
  classical
  exact (allBallots m).flatMap (fun b => if h : card b = k then [⟨b,h⟩] else [])
theorem mem_allCommittees {m k : Nat} (w : Committee m k) : w ∈ allCommittees m k := by
  classical
  apply List.mem_flatMap.mpr
  refine ⟨w.val,mem_allBallots _,?_⟩
  simp [w.property]

noncomputable def allJR (n m k : Nat) : List (Profile n m × Committee m k) := by
  classical
  exact ((allProfiles n m).flatMap (fun p => (allCommittees m k).map (fun w => (p,w)))).filter
    (fun a => decide (JR a.1 a.2))

theorem allJR_complete (n m k : Nat) (p : Profile n m) (w : Committee m k) :
    FromList (allJR n m k) p w ↔ JR p w := by
  classical
  have pair : (p,w) ∈ (allProfiles n m).flatMap
      (fun p => (allCommittees m k).map (fun w => (p,w))) :=
    List.mem_flatMap.mpr ⟨p,mem_allProfiles p,List.mem_map.mpr ⟨w,mem_allCommittees w,rfl⟩⟩
  simp [FromList,allJR,pair]

/- Fully concrete (c), with no enumeration or existence assumption. -/
theorem abc_decision (ver : Version) (n m k : Nat) :
    let L := allJR n m k
    let R := FromList (iterate (abcProblem ver n m k) L.length L)
    Sound (abcProblem ver n m k) R ∧
    (∀ T, Sound (abcProblem ver n m k) T → Below T R) ∧
    ((∃ T, Valid (abcProblem ver n m k) T) ↔ NonemptyRule R) :=
  deletion_correct _ _ (allJR_complete n m k)

#print axioms abc_decision
#print axioms abc_symmetry
#print axioms valid_union
#print axioms symmetrize_valid
#print axioms symmetrize_invariant
#print axioms deletion_correct
#print axioms empty_obstruction
#print axioms abc_union
#print axioms abc_deletion
end Candidate6
