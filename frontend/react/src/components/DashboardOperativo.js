import {
  Box,
  Card,
  CardContent,
  Grid,
  Typography,
} from '@mui/material';
import {
  CloudSync,
  HourglassEmpty,
  LocalHospital,
  Timer,
  Warning,
} from '@mui/icons-material';

import Charts from './Charts';
import MetricCard from './MetricCard';
import React from 'react';

function DashboardOperativo() {
  const metrics = [
    {
      icon: <LocalHospital sx={{ fontSize: 40, color: '#667eea' }} />,
      value: '47',
      label: 'Total Triajes Hoy',
      color: '#667eea',
    },
    {
      icon: <Warning sx={{ fontSize: 40, color: '#FF4136' }} />,
      value: '8',
      label: 'Críticos/Altos',
      color: '#FF4136',
    },
    {
      icon: <Timer sx={{ fontSize: 40, color: '#2ECC40' }} />,
      value: '6.5m',
      label: 'Tiempo Promedio',
      color: '#2ECC40',
    },
    {
      icon: <HourglassEmpty sx={{ fontSize: 40, color: '#FF851B' }} />,
      value: '5',
      label: 'Pendientes',
      color: '#FF851B',
    },
    {
      icon: <CloudSync sx={{ fontSize: 40, color: '#0074D9' }} />,
      value: '92%',
      label: 'Sincronización',
      color: '#0074D9',
    },
  ];

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        📊 Dashboard Operacional
      </Typography>
      <Typography variant="body2" color="text.secondary" gutterBottom>
        Monitoreo en tiempo real de la actividad de triaje
      </Typography>

      <Grid container spacing={3} sx={{ mt: 2 }}>
        {metrics.map((metric, index) => (
          <Grid item xs={12} sm={6} md={2.4} key={index}>
            <MetricCard {...metric} />
          </Grid>
        ))}
      </Grid>

      <Grid container spacing={3} sx={{ mt: 2 }}>
        <Grid item xs={12} md={8}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Flujo de Triajes por Hora
              </Typography>
              <Charts.AreaChart />
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Distribución por Nivel
              </Typography>
              <Charts.PieChart />
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      <Card sx={{ mt: 3 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            Últimos Triajes Registrados
          </Typography>
          <Charts.RecentTriajesTable />
        </CardContent>
      </Card>
    </Box>
  );
}

export default DashboardOperativo;