import { useEffect, useState } from "react";
import { Container, Grid, Card, CardContent, Typography } from "@mui/material";
import { Bar } from "react-chartjs-2";
import {
  Chart as ChartJS,
  BarElement,
  CategoryScale,
  LinearScale,
  Tooltip,
  Legend
} from "chart.js";

ChartJS.register(BarElement, CategoryScale, LinearScale, Tooltip, Legend);

function App() {
  const [students, setStudents] = useState([]);
  const [attendance, setAttendance] = useState([]);
  const [stats, setStats] = useState({});

  useEffect(() => {
    fetch("http://127.0.0.1:5000/api/students")
      .then(res => res.json())
      .then(data => setStudents(data));

    fetch("http://127.0.0.1:5000/api/attendance")
      .then(res => res.json())
      .then(data => setAttendance(data));

    fetch("http://127.0.0.1:5000/api/dashboard-stats")
      .then(res => res.json())
      .then(data => {
        console.log("Stats API Response:", data);
        setStats(data);
      })
  .catch(err => console.error("Stats Fetch Error:", err));
  }, []);  

  const chartData = {
    labels: ["Total Students", "Today Present"],
    datasets: [
      {
        label: "Attendance Overview",
        data: [stats.total_students || 0, stats.today_present || 0],
        backgroundColor: ["#1976d2", "#2e7d32"]
      }
    ]
  };

  return (
    <Container>
      <Typography variant="h4" sx={{ my: 4 }}>
        Smart Attendance Dashboard 🚀
      </Typography>

      <Grid container spacing={3}>
        <Grid item xs={6}>
          <Card>
            <CardContent>
              <Typography variant="h6">Total Students</Typography>
              <Typography variant="h4">{stats.total_students || 0}</Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={6}>
          <Card>
            <CardContent>
              <Typography variant="h6">Today Present</Typography>
              <Typography variant="h4">{stats.today_present || 0}</Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      <Typography variant="h5" sx={{ mt: 5 }}>
        Attendance Analytics
      </Typography>

      <Bar data={chartData} />

    </Container>
  );
}

export default App;