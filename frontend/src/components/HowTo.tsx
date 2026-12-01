import ExerciseDemo from "./ExerciseDemo";
import type { Exercise } from "../types/api";

/** Where to stand, from the exercise's name. */
export function cameraTip(name: string): string {
  if (/side-on/i.test(name)) return "Stand side-on to the camera.";
  if (/front-on/i.test(name)) return "Face the camera.";
  return "Face the camera with the moving joint clearly in view.";
}

/** What to do before starting: where to stand, the steps, and how many sets and repetitions. */
export default function HowTo({ exercise, level, sets, restS }: { exercise: Exercise; level: number; sets: number; restS: number }) {
  const lv = exercise.difficulty_levels[String(level)];
  return (
    <div className="howto">
      <h3>How to do: {exercise.name}</h3>
      <ExerciseDemo exercise={exercise} />
      <p><strong>Camera:</strong> {cameraTip(exercise.name)} Keep your whole body in the picture.</p>
      <ol>
        {(exercise.phases ?? []).map((p) => <li key={p.name}>{p.description}</li>)}
      </ol>
      {lv && (
        <p><strong>Plan:</strong> {sets} set{sets > 1 ? "s" : ""} of {lv.target_reps} repetitions{sets > 1 ? `, ${restS} seconds rest between sets` : ""}.
          Take at least {lv.min_rep_duration_s} seconds for each repetition. First do 2 or 3 slow ones so your range is learned.</p>
      )}
      <p className="muted">Illustrative guidance, not a prescription. Stop if you feel pain, and follow your physiotherapist.</p>
    </div>
  );
}
