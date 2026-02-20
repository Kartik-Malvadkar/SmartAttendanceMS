import { useEffect, useState } from "react";

function Attendance() {
  const [attendance, setAttendance] = useState([]);
  const [selectedDate, setSelectedDate] = useState("");

  const fetchAttendance = (date = "") => {
    let url = "http://127.0.0.1:5000/api/attendance";
    if (date) {
      url += `?date=${date}`;
    }

    fetch(url)
      .then(res => res.json())
      .then(data => setAttendance(data));
  };

  useEffect(() => {
    fetchAttendance();
  }, []);

  return (
    <div>
      <h2>Attendance</h2>

      <input
        type="date"
        value={selectedDate}
        onChange={(e) => {
          setSelectedDate(e.target.value);
          fetchAttendance(e.target.value);
        }}
      />

      <button
            onClick={() => {
                window.open("http://127.0.0.1:5000/api/export-attendance");
            }}
            style={{ marginBottom: "20px" }}
        >
            Export to Excel
        </button>

      <table border="1" cellPadding="10" style={{ marginTop: "20px" }}>
        <thead>
          <tr>
            <th>Name</th>
            <th>Roll No</th>
            <th>Class</th>
            <th>Date</th>
            <th>Time</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          {attendance.map(record => (
            <tr key={record.id}>
              <td>{record.name}</td>
              <td>{record.roll_no}</td>
              <td>{record.class}</td>
              <td>{record.date}</td>
              <td>{record.time}</td>
              <td>{record.status}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default Attendance;