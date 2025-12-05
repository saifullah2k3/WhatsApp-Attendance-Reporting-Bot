"""
Database operations for WhatsApp Bot
Handles Azure SQL Database connections and attendance queries
"""
import pyodbc
from config import Config
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AttendanceDatabase:
    """Azure SQL Database operations for attendance data"""
    
    def __init__(self):
        self.connection_string = Config.get_connection_string()
    
    def get_connection(self):
        """Establish database connection"""
        try:
            conn = pyodbc.connect(self.connection_string)
            logger.info("Database connection established")
            return conn
        except pyodbc.Error as e:
            logger.error(f"Database connection failed: {e}")
            raise
    
    def get_attendance_records(self, employee_name, month_year):
        """
        Retrieve attendance records for an employee in a given month
        
        Args:
            employee_name (str): Employee name (e.g., "John Doe")
            month_year (str): Month and year (e.g., "January 2024")
        
        Returns:
            list: List of tuples containing attendance records
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Parse month and year
            # This is a placeholder query - adjust based on your actual database schema
            query = """
                SELECT 
                    EmployeeID,
                    Name,
                    Date,
                    ClockIn,
                    ClockOut,
                    LateIn,
                    EarlyOut,
                    Absence,
                    Department
                FROM AttendanceRecords
                WHERE Name LIKE ? 
                AND FORMAT(Date, 'MMMM yyyy') = ?
                ORDER BY Date
            """
            
            cursor.execute(query, (f"%{employee_name}%", month_year))
            records = cursor.fetchall()
            
            # Convert to list of lists for compatibility with existing functions
            result = []
            for row in records:
                result.append([
                    row.EmployeeID,
                    row.Name,
                    row.Date.strftime('%Y-%m-%d') if hasattr(row.Date, 'strftime') else str(row.Date),
                    row.ClockIn.strftime('%H:%M') if hasattr(row.ClockIn, 'strftime') else str(row.ClockIn),
                    row.ClockOut.strftime('%H:%M') if hasattr(row.ClockOut, 'strftime') else str(row.ClockOut),
                    row.LateIn if row.LateIn else 'No',
                    row.EarlyOut if row.EarlyOut else 'No',
                    row.Absence if row.Absence else 'No',
                    row.Department
                ])
            
            cursor.close()
            conn.close()
            
            logger.info(f"Retrieved {len(result)} records for {employee_name} - {month_year}")
            return result
            
        except pyodbc.Error as e:
            logger.error(f"Database query failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Error processing records: {e}")
            raise
    
    def get_employee_summary(self, employee_name, month_year):
        """
        Get summary statistics for an employee's attendance
        
        Args:
            employee_name (str): Employee name
            month_year (str): Month and year
        
        Returns:
            dict: Summary statistics
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # This is a placeholder query - adjust based on your actual database schema
            query = """
                SELECT 
                    COUNT(*) as TotalDays,
                    SUM(CASE WHEN Absence = 'No' OR Absence IS NULL THEN 1 ELSE 0 END) as PresentDays,
                    SUM(CASE WHEN LateIn = 'Yes' THEN 1 ELSE 0 END) as LateDays,
                    SUM(CASE WHEN EarlyOut = 'Yes' THEN 1 ELSE 0 END) as EarlyOutDays,
                    SUM(CASE WHEN Absence = 'Yes' THEN 1 ELSE 0 END) as AbsentDays
                FROM AttendanceRecords
                WHERE Name LIKE ?
                AND FORMAT(Date, 'MMMM yyyy') = ?
            """
            
            cursor.execute(query, (f"%{employee_name}%", month_year))
            row = cursor.fetchone()
            
            summary = {
                'Total Days': row.TotalDays or 0,
                'Present': row.PresentDays or 0,
                'Late': row.LateDays or 0,
                'Early Out': row.EarlyOutDays or 0,
                'Absent': row.AbsentDays or 0
            }
            
            cursor.close()
            conn.close()
            
            logger.info(f"Summary for {employee_name} - {month_year}: {summary}")
            return summary
            
        except pyodbc.Error as e:
            logger.error(f"Database summary query failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            raise
    
    def test_connection(self):
        """Test database connection"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()
            cursor.close()
            conn.close()
            logger.info("✅ Database connection test successful")
            return True
        except Exception as e:
            logger.error(f"❌ Database connection test failed: {e}")
            return False


# Standalone function for testing
def test_connection():
    """Test database connection (for manual testing)"""
    Config.validate()
    db = AttendanceDatabase()
    return db.test_connection()


if __name__ == "__main__":
    # Quick test when run directly
    print("Testing database connection...")
    test_connection()
