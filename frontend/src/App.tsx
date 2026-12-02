import { lazy, Suspense, type ReactElement } from "react";
import { Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import AccountPage from "./pages/AccountPage";
import Landing from "./pages/Landing";
import Library from "./pages/Library";
import PlanPage from "./pages/PlanPage";
import NotFound from "./pages/NotFound";
import Settings from "./pages/Settings";

// heavy pages (charts, pose estimation) load on demand so the landing page stays light
const Dashboard = lazy(() => import("./pages/Dashboard"));
const ProgressReport = lazy(() => import("./pages/ProgressReport"));
const Research = lazy(() => import("./pages/Research"));
const SessionPage = lazy(() => import("./pages/SessionPage"));
const PoseAnalysis = lazy(() => import("./pages/PoseAnalysis"));
const Collect = lazy(() => import("./pages/Collect"));
const Room3D = lazy(() => import("./pages/Room3D"));
const ARMode = lazy(() => import("./pages/ARMode"));
const SessionSummary = lazy(() => import("./pages/SessionSummary"));

const wait = (el: ReactElement) => <Suspense fallback={<p className="muted">Loading...</p>}>{el}</Suspense>;

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Landing />} />
        <Route path="exercises" element={<Library />} />
        <Route path="session" element={wait(<SessionPage />)} />
        <Route path="analysis" element={wait(<PoseAnalysis />)} />
        <Route path="collect" element={wait(<Collect />)} />
        <Route path="room" element={wait(<Room3D />)} />
        <Route path="ar" element={wait(<ARMode />)} />
        <Route path="sessions/:id" element={wait(<SessionSummary />)} />
        <Route path="dashboard" element={wait(<Dashboard />)} />
        <Route path="report" element={wait(<ProgressReport />)} />
        <Route path="plan" element={<PlanPage />} />
        <Route path="research" element={wait(<Research />)} />
        <Route path="settings" element={<Settings />} />
        <Route path="account" element={<AccountPage />} />
        <Route path="*" element={<NotFound />} />
      </Route>
    </Routes>
  );
}
