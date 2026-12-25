CREATE DATABASE IF NOT EXISTS cinema CHARACTER SET utf8mb4;
USE cinema;
DROP TABLE IF EXISTS bookings_safe, bookings_unsafe, showtime_seats;

CREATE TABLE showtime_seats (
  showtime_id INT, seat_no VARCHAR(4),
  status ENUM('available','booked') NOT NULL DEFAULT 'available',
  PRIMARY KEY (showtime_id, seat_no)
) ENGINE=InnoDB;

-- UNIQUE: last line of defence against double booking
CREATE TABLE bookings_safe (
  booking_id INT AUTO_INCREMENT PRIMARY KEY,
  showtime_id INT, seat_no VARCHAR(4), user_name VARCHAR(50),
  UNIQUE (showtime_id, seat_no)
) ENGINE=InnoDB;

-- No UNIQUE: used only to demonstrate the problem
CREATE TABLE bookings_unsafe (
  booking_id INT AUTO_INCREMENT PRIMARY KEY,
  showtime_id INT, seat_no VARCHAR(4), user_name VARCHAR(50)
) ENGINE=InnoDB;

INSERT INTO showtime_seats (showtime_id, seat_no)
SELECT 1, CONCAT(r.c, n.i) FROM
 (SELECT 'A' c UNION SELECT 'B' UNION SELECT 'C' UNION SELECT 'D') r,
 (SELECT 1 i UNION SELECT 2 UNION SELECT 3 UNION SELECT 4
  UNION SELECT 5 UNION SELECT 6) n;
