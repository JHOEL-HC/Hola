import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Estudiantes from './pages/Estudiantes';
import Asistencia from './pages/Asistencia';
import Historial from './pages/Historial';
import Layout from './components/Layout';
import './App.css';

// Componente de ruta protegida
const ProtectedRoute = ({ children, roles }) => {
  const { isAuthenticated, hasRole, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (!isAuthenticated()) {
    return <Navigate to="/login" replace />;
  }

  if (roles && !hasRole(roles)) {
    return <Navigate to="/dashboard" replace />;
  }

  return children;
};

function AppContent() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Ruta pública */}
        <Route path="/login" element={<Login />} />

        {/* Rutas protegidas */}
        <Route
          path="/dashboard"
          element={
            <ProtectedRoute>
              <Layout>
                <Dashboard />
              </Layout>
            </ProtectedRoute>
          }
        />

        <Route
          path="/estudiantes"
          element={
            <ProtectedRoute roles={['administrador']}>
              <Layout>
                <Estudiantes />
              </Layout>
            </ProtectedRoute>
          }
        />

        <Route
          path="/asistencia"
          element={
            <ProtectedRoute roles={['administrador', 'docente']}>
              <Layout>
                <Asistencia />
              </Layout>
            </ProtectedRoute>
          }
        />

        <Route
          path="/historial"
          element={
            <ProtectedRoute>
              <Layout>
                <Historial />
              </Layout>
            </ProtectedRoute>
          }
        />

        {/* Páginas placeholder para otras rutas */}
        <Route
          path="/docentes"
          element={
            <ProtectedRoute roles={['administrador']}>
              <Layout>
                <div className="text-center py-12">
                  <h2 className="text-2xl font-bold text-gray-700">Módulo de Docentes</h2>
                  <p className="text-gray-500 mt-2">En desarrollo</p>
                </div>
              </Layout>
            </ProtectedRoute>
          }
        />

        <Route
          path="/cursos"
          element={
            <ProtectedRoute roles={['administrador']}>
              <Layout>
                <div className="text-center py-12">
                  <h2 className="text-2xl font-bold text-gray-700">Módulo de Cursos</h2>
                  <p className="text-gray-500 mt-2">En desarrollo</p>
                </div>
              </Layout>
            </ProtectedRoute>
          }
        />

        <Route
          path="/grados-secciones"
          element={
            <ProtectedRoute roles={['administrador']}>
              <Layout>
                <div className="text-center py-12">
                  <h2 className="text-2xl font-bold text-gray-700">Módulo de Grados y Secciones</h2>
                  <p className="text-gray-500 mt-2">En desarrollo</p>
                </div>
              </Layout>
            </ProtectedRoute>
          }
        />

        <Route
          path="/asignaciones"
          element={
            <ProtectedRoute roles={['administrador', 'docente']}>
              <Layout>
                <div className="text-center py-12">
                  <h2 className="text-2xl font-bold text-gray-700">Módulo de Asignaciones</h2>
                  <p className="text-gray-500 mt-2">En desarrollo</p>
                </div>
              </Layout>
            </ProtectedRoute>
          }
        />

        <Route
          path="/reportes"
          element={
            <ProtectedRoute roles={['administrador', 'docente']}>
              <Layout>
                <div className="text-center py-12">
                  <h2 className="text-2xl font-bold text-gray-700">Módulo de Reportes</h2>
                  <p className="text-gray-500 mt-2">En desarrollo</p>
                </div>
              </Layout>
            </ProtectedRoute>
          }
        />

        <Route
          path="/auditoria"
          element={
            <ProtectedRoute roles={['administrador']}>
              <Layout>
                <div className="text-center py-12">
                  <h2 className="text-2xl font-bold text-gray-700">Módulo de Auditoría</h2>
                  <p className="text-gray-500 mt-2">En desarrollo</p>
                </div>
              </Layout>
            </ProtectedRoute>
          }
        />

        {/* Redirección por defecto */}
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="*" element={<Navigate to="/dashboard" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

function App() {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  );
}

export default App;
