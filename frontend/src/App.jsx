import React from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import Layout from "./components/Layout";
import Inicio from "./pages/Inicio";
import MiPerfil from "./pages/MiPerfil";
import MisCursos from "./pages/MisCursos";
import Biblioteca from "./pages/Biblioteca";
import Analytics from "./pages/Analytics";

function App() {
  return (
    <Router>
      <Layout>
        <Routes>
          <Route path="/" element={<Inicio />} />
          <Route path="/mi-perfil" element={<MiPerfil />} />
          <Route path="/mis-cursos" element={<MisCursos />} />
          <Route path="/biblioteca" element={<Biblioteca />} />
          <Route path="/analytics" element={<Analytics />} />
        </Routes>
      </Layout>
    </Router>
  );
}

export default App;
