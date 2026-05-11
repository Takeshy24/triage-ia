import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import {
  Chip,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
} from '@mui/material';

import React from 'react';

const COLORS = {
  critico: '#FF4136',
  alto: '#FF851B',
  moderado: '#0074D9',
  bajo: '#2ECC40',
};

function AreaChartComponent({ dataType = 'hourly' }) {
  const hourlyData = [
    { hora: '08:00', triajes: 3 },
    { hora: '09:00', triajes: 5 },
    { hora: '10:00', triajes: 8 },
    { hora: '11:00', triajes: 12 },
    { hora: '12:00', triajes: 10 },
    { hora: '13:00', triajes: 7 },
    { hora: '14:00', triajes: 9 },
    { hora: '15:00', triajes: 11 },
    { hora: '16:00', triajes: 8 },
    { hora: '17:00', triajes: 6 },
  ];

  const weeklyData = [
    { name: 'Sem 1', Triajes: 280, Urgencias: 45 },
    { name: 'Sem 2', Triajes: 295, Urgencias: 48 },
    { name: 'Sem 3', Triajes: 310, Urgencias: 52 },
    { name: 'Sem 4', Triajes: 305, Urgencias: 50 },
    { name: 'Sem 5', Triajes: 320, Urgencias: 55 },
    { name: 'Sem 6', Triajes: 335, Urgencias: 58 },
  ];

  const data = dataType === 'hourly' ? hourlyData : weeklyData;
  const dataKey = dataType === 'hourly' ? 'triajes' : 'Triajes';
  const xKey = dataType === 'hourly' ? 'hora' : 'name';

  return (
    <ResponsiveContainer width="100%" height={300}>
      <AreaChart data={data}>
        <defs>
          <linearGradient id="colorTriajes" x1="0" y1="0" x2="0" y2="1">
            <stop offset="5%" stopColor="#667eea" stopOpacity={0.8}/>
            <stop offset="95%" stopColor="#667eea" stopOpacity={0}/>
          </linearGradient>
        </defs>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey={xKey} />
        <YAxis />
        <Tooltip />
        <Area type="monotone" dataKey={dataKey} stroke="#667eea" fillOpacity={1} fill="url(#colorTriajes)" />
        {dataType === 'weekly' && (
          <Area type="monotone" dataKey="Urgencias" stroke="#FF4136" fill="none" />
        )}
      </AreaChart>
    </ResponsiveContainer>
  );
}

function PieChartComponent() {
  const data = [
    { name: 'Crítico', value: 3, color: COLORS.critico },
    { name: 'Alto', value: 5, color: COLORS.alto },
    { name: 'Moderado', value: 18, color: COLORS.moderado },
    { name: 'Bajo', value: 21, color: COLORS.bajo },
  ];

  return (
    <ResponsiveContainer width="100%" height={300}>
      <PieChart>
        <Pie
          data={data}
          cx="50%"
          cy="50%"
          innerRadius={60}
          outerRadius={100}
          paddingAngle={5}
          dataKey="value"
          label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
        >
          {data.map((entry, index) => (
            <Cell key={`cell-${index}`} fill={entry.color} />
          ))}
        </Pie>
        <Tooltip />
      </PieChart>
    </ResponsiveContainer>
  );
}

function BarChartComponent() {
  const data = [
    { name: 'Dr. García', Triajes: 450, Tiempo: 7.2 },
    { name: 'Enf. López', Triajes: 380, Tiempo: 8.5 },
    { name: 'Dr. Martínez', Triajes: 420, Tiempo: 7.8 },
    { name: 'Enf. Pérez', Triajes: 350, Tiempo: 9.1 },
  ];

  return (
    <ResponsiveContainer width="100%" height={300}>
      <BarChart data={data}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="name" />
        <YAxis />
        <Tooltip />
        <Legend />
        <Bar dataKey="Triajes" fill="#667eea" />
        <Bar dataKey="Tiempo" fill="#FF851B" />
      </BarChart>
    </ResponsiveContainer>
  );
}

function RadarChartComponent() {
  const data = [
    { subject: 'Sincronización', A: 94.3, B: 95, fullMark: 100 },
    { subject: 'Tiempo < 15min', A: 87.5, B: 90, fullMark: 100 },
    { subject: 'Documentación', A: 91.2, B: 95, fullMark: 100 },
    { subject: 'Satisfacción', A: 84.0, B: 85, fullMark: 100 },
  ];

  return (
    <ResponsiveContainer width="100%" height={300}>
      <RadarChart data={data}>
        <PolarGrid />
        <PolarAngleAxis dataKey="subject" />
        <PolarRadiusAxis angle={30} domain={[0, 100]} />
        <Radar name="Actual" dataKey="A" stroke="#667eea" fill="#667eea" fillOpacity={0.6} />
        <Radar name="Objetivo" dataKey="B" stroke="#2ECC40" fill="#2ECC40" fillOpacity={0.3} />
        <Legend />
      </RadarChart>
    </ResponsiveContainer>
  );
}

function RecentTriajesTable() {
  const triajes = [
    { id: 1047, paciente: 'Ana García', nivel: 'Crítico', estado: 'En Progreso', hora: '14:32', espera: '5min' },
    { id: 1046, paciente: 'Carlos Ruiz', nivel: 'Alto', estado: 'Pendiente', hora: '14:28', espera: '12min' },
    { id: 1045, paciente: 'María López', nivel: 'Moderado', estado: 'Completado', hora: '14:15', espera: '8min' },
    { id: 1044, paciente: 'José Martínez', nivel: 'Bajo', estado: 'Completado', hora: '14:10', espera: '15min' },
    { id: 1043, paciente: 'Laura Torres', nivel: 'Alto', estado: 'En Progreso', hora: '14:05', espera: '3min' },
  ];

  const getColor = (nivel) => {
    return COLORS[nivel.toLowerCase()] || '#grey';
  };

  return (
    <TableContainer component={Paper} elevation={0}>
      <Table size="small">
        <TableHead>
          <TableRow sx={{ backgroundColor: '#f5f5f5' }}>
            <TableCell>ID</TableCell>
            <TableCell>Paciente</TableCell>
            <TableCell>Nivel</TableCell>
            <TableCell>Estado</TableCell>
            <TableCell>Hora</TableCell>
            <TableCell>Espera</TableCell>
          </TableRow>
        </TableHead>
        <TableBody>
          {triajes.map((row) => (
            <TableRow key={row.id} hover>
              <TableCell>{row.id}</TableCell>
              <TableCell>{row.paciente}</TableCell>
              <TableCell>
                <Chip
                  label={row.nivel}
                  size="small"
                  sx={{
                    backgroundColor: getColor(row.nivel),
                    color: 'white',
                    fontWeight: 'bold',
                  }}
                />
              </TableCell>
              <TableCell>{row.estado}</TableCell>
              <TableCell>{row.hora}</TableCell>
              <TableCell>{row.espera}</TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </TableContainer>
  );
}

const Charts = {
  AreaChart: AreaChartComponent,
  PieChart: PieChartComponent,
  BarChart: BarChartComponent,
  RadarChart: RadarChartComponent,
  RecentTriajesTable,
};

export default Charts;