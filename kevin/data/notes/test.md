GENERIC

STANLEY

Perfect — let’s do this like the Protected Objects & Records revision notes you loved.
Here’s your Stanley = Generics revision path: both technical precision + story hooks so you can recall fast.

⸻

📓 Revision Notes – Generics (Stanley Hudso)



⸻

1. 🔑 Core Idea
	•	Generics in Ada = write one template of code, reuse it with different types/behaviors.
	•	Stanley Hudson = the same worker (mechanism) every day, but corporate can change the policy that drives what “counts.”

⸻

2. 🧩 Structure of Generics
	•	Generic Specification

generic
   type Item is private;
package Stack is
   procedure Push(X : in Item);
   function Pop return Item;
end Stack;

	•	type Item is private → Placeholder for any type.
	•	Package spec = HR contract: “Stanley can work on something, but you decide what.”

	•	Generic Body

package body Stack is
   -- implementation works for any Item
end Stack;

	•	Body = Stanley’s grind: mechanism never changes (he files, he pushes/pops, etc.).

	•	Instantiation

package Int_Stack is new Stack(Item => Integer);
package Str_Stack is new Stack(Item => String);

	•	Like corporate saying: “Stanley, today measure sales” vs. “Stanley, today measure complaints.”
	•	Same worker, different focus.

⸻

3. ⚙️ Key Features & Policies
	1.	Mechanism stays the same (push, pop, compare, select).
	2.	Policy changes with instantiation (what type/metric he’s applied to).
	3.	Private / Limited private
	•	private → client can see the type exists, but not its internals.
	•	limited private → even stricter: can’t copy/assign directly. Must go through APIs.
	•	Analogy: You know Stanley has moods and metrics, but you can’t directly change them — you must go through corporate processes (APIs like Make_Sale, Attend_Meeting).

⸻

4. 🧑‍💼 Analogy Layer – Stanley at Work
	•	Stanley = Generic worker
	•	He’s always at his desk, crossword open.
	•	Whatever corporate tells him to measure → he applies his “template.”
	•	Corporate (the coder)
	•	Decides: is it sales, complaints, or attendance?
	•	Provides the instantiation.
	•	Stanley doesn’t care what he’s measuring. The shape of his mechanism stays identical.

⸻

5. 🔍 Technical Example – Generic Chooser

generic
   with function Better (Left, Right : Employee) return Boolean;
package Chooser is
   function Best (A, B : Employee) return Employee;
end Chooser;

package body Chooser is
   function Best (A, B : Employee) return Employee is
   begin
      if Better(A, B) then
         return A;
      else
         return B;
      end if;
   end Best;
end Chooser;

	•	Mechanism: Chooser always compares two employees.
	•	Policy: You inject Better (sales-based, complaints-based, etc.).
	•	Stanley analogy:
	•	He always uses the same ruler.
	•	Corporate hands him different “policies” (complaints, sales, punctuality).
	•	Stanley applies it without caring what it is.

⸻

6. ⚡ Memory Hook
	•	Think: “Stanley is boring but versatile.”
	•	He never changes how he works (mechanism).
	•	You (corporate) decide what metric matters (policy).
	•	He can be reused endlessly across contexts.

⸻

✅ With this, you can recall:
	•	Spec vs body = HR contract vs daily grind.
	•	Instantiation = corporate plugs in metric.
	•	Private/limited private = only APIs can touch his inner workings.
	•	Chooser example = Stanley always compares, but corporate defines Better.

⸻
