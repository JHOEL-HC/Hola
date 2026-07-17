import React, { useEffect, useState } from 'react';
import { Chart as ChartJS, ArcElement, CategoryScale, LinearScale, BarElement, LineElement, PointElement, Title, Tooltip, Legend } from 'chart.js';
import { Pie, Bar, Line } from 'react-chartjs-2';
import { dashboardAPI, handleApiError } from '../services/api';
import { useAuth } from '../context/AuthContext';

ChartJS.register(ArcElement, CategoryScale, LinearScale, BarElement, LineElement, PointElement, Title, Tooltip, Legend);

const Dashboard = () => {
  const [stats, setStats] = useState(null);
  const [graficoAsistencia, setGraficoAsistencia] = useState(null);
  const [graficoMensual, setGraficoMensual] = useState(null);
  const [loading, setLoading] = useState(true);
  const { user } = useAuth();

  useEffect(() => {
    cargarDatos();
  }, []);

  const cargarDatos = async () => {
    try {
      const [statsRes, graficoRes, mensualRes] = await Promise.all([
        dashboardAPI.getEstadisticas(),
        dashboardAPI.getGraficoAsistencia(),
        dashboardAPI.getGraficoMensual()
      ]);

      setStats(statsRes.data);
      setGraficoAsistencia(graficoRes.data);
      setGraficoMensual(mensualRes.data);
    } catch (error) {
      handleApiError(error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="text-center">
          <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Cargando datos...</p>
        </div>
      </div>
    );
  }

  const tarjetas = [
    { titulo: 'Total Estudiantes', valor: stats?.total_estudiantes || 0, icono: '👨‍🎓', color: 'blue' },
    { titulo: 'Total Docentes', valor: stats?.total_docentes || 0, icono: '👨‍🏫', color: 'green' },
    { titulo: 'Total Cursos', valor: stats?.total_cursos || 0, icono: '📚', color: 'purple' },
    { titulo: 'Asistencias', valor: stats?.total_asistencias || 0, icono: '✅', color: 'indigo' },
    { titulo: 'Tardanzas', valor: stats?.total_tardanzas || 0, icono: '⏰', color: 'yellow' },
    { titulo: 'Faltas', valor: stats?.total_faltas || 0, icono: '❌', color: 'red' },
  ];

  const dataPie = {
    labels: graficoAsistencia?.map(item => item.estado) || [],
    datasets: [{
      data: graficoAsistencia?.map(item => item.cantidad) || [],
      backgroundColor: ['#10b981', '#f59e0b', '#ef4444', '#3b82f6'],
      borderWidth: 2,
      borderColor: '#fff'
    }]
  };

  return (
    <div className="space-y-6">
      {/* Bienvenida */}
      <div className="bg-gradient-to-r from-blue-600 to-blue-700 rounded-xl p-6 text-white shadow-lg">
        <h1 className="text-3xl font-bold">¡Bienvenido, {user?.nombres || user?.username}!</h1>
        <p className="mt-2 text-blue-100">Sistema de Control y Gestión de Asistencia</p>
      </div>

      {/* Tarjetas de Estadísticas */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
        {tarjetas.map((tarjeta, index) => (
          <div
            key={index}
            className={`bg-white rounded-xl shadow-md p-6 border-l-4 border-${tarjeta.color}-500 hover:shadow-lg transition`}
            data-testid={`stat-card-${tarjeta.titulo.toLowerCase().replace(/\s/g, '-')}`}
          >
            <div className="flex items-center justify-between">
              <div>
                <p className="text-gray-500 text-sm font-medium">{tarjeta.titulo}</p>
                <p className={`text-3xl font-bold text-${tarjeta.color}-600 mt-2`}>{tarjeta.valor}</p>
              </div>
              <div className="text-4xl">{tarjeta.icono}</div>
            </div>
          </div>
        ))}
      </div>

      {/* Porcentaje General */}
      <div className="bg-gradient-to-r from-green-500 to-green-600 rounded-xl p-6 text-white shadow-lg">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-xl font-semibold">Porcentaje General de Asistencia</h3>
            <p className="text-green-100 mt-1">Promedio del período actual</p>
          </div>
          <div className="text-5xl font-bold">{stats?.porcentaje_asistencia || 0}%</div>
        </div>
        <div className="mt-4 bg-white/20 rounded-full h-3 overflow-hidden">
          <div
            className="bg-white h-full transition-all duration-500"
            style={{ width: `${stats?.porcentaje_asistencia || 0}%` }}
          ></div>
        </div>
      </div>

      {/* Gráficos */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Gráfico de Pastel */}
        <div className="bg-white rounded-xl shadow-md p-6">
          <h3 className="text-lg font-semibold text-gray-800 mb-4">Distribución de Asistencia</h3>
          <div className="h-80 flex items-center justify-center">
            <Pie data={dataPie} options={{ maintainAspectRatio: false, responsive: true }} />
          </div>
        </div>

        {/* Información Adicional */}
        <div className="bg-white rounded-xl shadow-md p-6">
          <h3 className="text-lg font-semibold text-gray-800 mb-4">Resumen del Sistema</h3>
          <div className="space-y-4">
            {graficoAsistencia?.map((item, index) => (
              <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <span className="font-medium text-gray-700">{item.estado}</span>
                <span className="text-2xl font-bold text-blue-600">{item.cantidad}</span>
              </div>
            ))}
          </div>
          <div className="mt-6 p-4 bg-blue-50 rounded-lg border border-blue-200">
            <p className="text-sm text-blue-800">
              <strong>Nota:</strong> Las estadísticas se actualizan en tiempo real con cada registro de asistencia.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
