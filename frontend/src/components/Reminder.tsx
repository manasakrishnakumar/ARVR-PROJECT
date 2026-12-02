import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { markReminded, reminderDue } from "../pose/plan";

/** Shows the daily exercise reminder while the app is open (plus a system notification if the person allowed it). */
export default function Reminder() {
  const [show, setShow] = useState(false);
  useEffect(() => {
    const check = () => {
      if (!reminderDue()) return;
      markReminded(); setShow(true);
      if ("Notification" in window && Notification.permission === "granted") new Notification("ARVR: time for your exercises");
    };
    check();
    const id = window.setInterval(check, 30000);
    return () => window.clearInterval(id);
  }, []);
  if (!show) return null;
  return <div className="notice banner" role="alert">Time for your exercises. <Link to="/plan">Open my plan</Link> <button type="button" onClick={() => setShow(false)}>Dismiss</button></div>;
}
