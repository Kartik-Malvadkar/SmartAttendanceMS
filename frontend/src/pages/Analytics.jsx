import { useEffect, useState } from "react";

function Analytics() {
  const [data, setData] = useState([]);

  useEffect(() => {
    fetch("http://127.0.0.1:5000/api/attendance-percentage")
      .then(res => res.json())
      .then(data => setData(data));
  }, []);

  return (
    <div>
      <h2>Attendance Percentage</h2>

      <table border="1" cellPadding="10">
        <thead>
          <tr>
            <th>Name</th>
            <th>Roll No</th>
            <th>Total Present</th>
            <th>Percentage</th>
          </tr>
        </thead>
        <tbody>
          {data.map(student => (
            <tr
                key={student.id}
                style={{
                color: student.percentage < 75 ? "red" : "inherit"
                }}
            >
              <td>{student.name}</td>
              <td>{student.roll_no}</td>
              <td>{student.total_present}</td>
              <td>{student.percentage}%</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default Analytics;