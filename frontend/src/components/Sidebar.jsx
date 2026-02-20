import { Drawer, List, ListItemButton, ListItemText } from "@mui/material";
import { Link } from "react-router-dom";

const Sidebar = () => {
  return (
    <Drawer variant="permanent" anchor="left">
      <List sx={{ width: 200 }}>
        <ListItemButton component={Link} to="/">
          <ListItemText primary="Dashboard" />
        </ListItemButton>

        <ListItemButton component={Link} to="/students">
          <ListItemText primary="Students" />
        </ListItemButton>

        <ListItemButton component={Link} to="/attendance">
          <ListItemText primary="Attendance" />
        </ListItemButton>

        <ListItemButton component={Link} to="/analytics">
          <ListItemText primary="Analytics" />
        </ListItemButton>

        <ListItemButton
          onClick={() => {
            localStorage.removeItem("loggedIn");
            window.location.reload();
          }}
        >
          <ListItemText primary="Logout" />
        </ListItemButton>
      </List>
    </Drawer>
  );
};

export default Sidebar;