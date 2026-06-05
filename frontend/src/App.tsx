import { BrowserRouter, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import Home from "./pages/Home";
import Assess from "./pages/Assess";
import WhatIf from "./pages/WhatIf";
import Insights from "./pages/Insights";
import Explorer from "./pages/Explorer";
import Ethics from "./pages/Ethics";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<Home />} />
          <Route path="/assess" element={<Assess />} />
          <Route path="/what-if" element={<WhatIf />} />
          <Route path="/insights" element={<Insights />} />
          <Route path="/explorer" element={<Explorer />} />
          <Route path="/ethics" element={<Ethics />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
