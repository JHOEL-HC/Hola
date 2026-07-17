import React, { useState } from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const Layout = ({ children }) => {
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const { user, logout, hasRole } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const menuItems = [
    { name: 'Dashboard', path: '/dashboard', icon: '📊', roles: ['administrador', 'docente', 'estudiante'] },
    { name: 'Estudiantes', path: '/estudiantes', icon: '👨‍🎓', roles: ['administrador'] },
    { name: 'Docentes', path: '/docentes', icon: '👨‍🏫', roles: ['administrador'] },
    { name: 'Cursos', path: '/cursos', icon: '📚', roles: ['administrador'] },
    { name: 'Grados y Secciones', path: '/grados-secciones', icon: '🏫', roles: ['administrador'] },
    { name: 'Asignaciones', path: '/asignaciones', icon: '📝', roles: ['administrador', 'docente'] },
    { name: 'Asistencia', path: '/asistencia', icon: '✅', roles: ['administrador', 'docente'] },
    { name: 'Historial', path: '/historial', icon: '📋', roles: ['administrador', 'docente', 'estudiante'] },
    { name: 'Reportes', path: '/reportes', icon: '📈', roles: ['administrador', 'docente'] },
    { name: 'Auditoría', path: '/auditoria', icon: '🔍', roles: ['administrador'] },
  ];

  const filteredMenu = menuItems.filter(item => hasRole(item.roles));

  const isActive = (path) => location.pathname === path;

  return (
    <div className="min-h-screen bg-gray-50 flex">
      {/* Sidebar */}
      <div className={`${sidebarOpen ? 'w-64' : 'w-20'} bg-gradient-to-b from-blue-800 to-blue-900 text-white transition-all duration-300 flex flex-col`}>
        {/* Header */}
        <div className="p-4 border-b border-blue-700">
          <div className="flex items-center justify-between">
            {sidebarOpen && (
              <div>
                <h1 className="text-xl font-bold">Honoris School</h1>
                <p className="text-xs text-blue-200">Sistema de Asistencia</p>
              </div>
            )}
            <button
              onClick={() => setSidebarOpen(!sidebarOpen)}
              className="p-2 hover:bg-blue-700 rounded-lg transition"
            >
              {sidebarOpen ? '←' : '→'}
            </button>
          </div>
        </div>

        {/* Menu */}
        <nav className="flex-1 p-4 overflow-y-auto">
          <ul className="space-y-2">
            {filteredMenu.map((item) => (
              <li key={item.path}>
                <Link
                  to={item.path}
                  className={`flex items-center p-3 rounded-lg transition ${
                    isActive(item.path)
                      ? 'bg-blue-600 shadow-lg'
                      : 'hover:bg-blue-700'
                  }`}
                  data-testid={`menu-${item.name.toLowerCase().replace(/\s/g, '-')}`}
                >
                  <span className="text-2xl">{item.icon}</span>
                  {sidebarOpen && <span className="ml-3">{item.name}</span>}
                </Link>
              </li>
            ))}
          </ul>
        </nav>

        {/* User Info */}
        <div className="p-4 border-t border-blue-700">
          <div className="flex items-center">
            <div className="w-10 h-10 bg-blue-600 rounded-full flex items-center justify-center">
              {user?.nombres?.charAt(0) || user?.username?.charAt(0).toUpperCase()}
            </div>
            {sidebarOpen && (
              <div className="ml-3 flex-1">
                <p className="text-sm font-semibold">{user?.nombres || user?.username}</p>
                <p className="text-xs text-blue-200 capitalize">{user?.rol}</p>
              </div>
            )}
          </div>
          {sidebarOpen && (
            <button
              onClick={logout}
              className="w-full mt-3 bg-red-600 hover:bg-red-700 text-white py-2 rounded-lg text-sm transition"
              data-testid="logout-button"
            >
              Cerrar Sesión
            </button>
          )}
        </div>
      </div>

      {/* Main Content */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Top Bar */}
        <header className="bg-white shadow-sm border-b border-gray-200">
          <div className="px-6 py-4 flex justify-between items-center">
            <h2 className="text-2xl font-bold text-gray-800">
              {menuItems.find(item => isActive(item.path))?.name || 'Sistema de Asistencia'}
            </h2>
            <div className="flex items-center space-x-4">
              <span className="text-sm text-gray-600">
                {new Date().toLocaleDateString('es-ES', { 
                  weekday: 'long', 
                  year: 'numeric', 
                  month: 'long', 
                  day: 'numeric' 
                })}
              </span>
            </div>
          </div>
        </header>

        {/* Page Content */}
        <main className="flex-1 overflow-auto p-6">
          {children}
        </main>
      </div>
    </div>
  );
};

export default Layout;
