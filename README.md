# 📊 Event & Speaker Analysis Dashboard

Smart event selection and networking intelligence system for marketing teams.

## 🎯 Purpose

This dashboard helps you:
- **Select Events**: Identify which events are worth attending
- **Track Quality**: Monitor event quality trends over time
- **Network Smart**: Find the right people to connect with

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Application
```bash
streamlit run app.py
```

### 3. Upload Your Data
- **Master_Data.csv** → Events you attended in the past
- **Master_Data_New.csv** → Events you're considering this year

### 4. Explore Insights
Navigate through the 3 pages in the sidebar:
- 📊 **Overview** → Event recommendations
- 🎯 **Event Quality** → Trend analysis
- 👥 **Speaker Intelligence** → Networking strategy

## 📋 Data Format

Your CSV files must have these 4 columns:

| Column Name   | Description                | Example                          |
|---------------|----------------------------|----------------------------------|
| Speaker Name  | Full name of speaker       | "Ajay Singh"                    |
| Designation   | Job title                  | "Chief Supply Chain Officer"    |
| Company Name  | Organization               | "Hindustan Platinum"            |
| Event         | Event name                 | "Auto Supply Chain Summit 2025" |

## 🎨 Features

### Page 1: Overview Dashboard
- 🆕 NEW vs 🔄 RETURNING event classification
- Event quality distribution
- Topic categorization
- Top 5 event recommendations
- Downloadable event lists

### Page 2: Event Quality & Trends
- Year-over-year quality comparison
- Event lifecycle analysis (Growing/Stable/Declining)
- C-Level presence trends
- Quality improvement tracking
- Portfolio health score

### Page 3: Speaker Intelligence
- 🔄 KNOWN contacts (people you met before)
- 🆕 NEW prospects (fresh opportunities)
- 🚀 JOB CHANGES detection
- Priority scoring for networking
- Contact list exports

## 📥 Outputs

The dashboard generates downloadable CSVs for:
- Top recommended events
- New event opportunities
- Improved quality events
- Reconnect contact lists
- New prospect lists
- C-Level executive contacts
- Job changes report

## 🔧 Technical Stack

- **Frontend**: Streamlit
- **Data Processing**: Pandas
- **Visualizations**: Plotly
- **Python**: 3.8+

## 📞 Support

For questions or issues:
1. Check the "How to Use" guide in the app
2. Review CSV format requirements
3. Contact your technical support team

## 🎯 Business Value

**For Marketing Teams:**
- Optimize event budget allocation
- Identify high-ROI events
- Build targeted contact lists
- Track networking opportunities

**For Management:**
- Data-driven event decisions
- Quality trend reports
- Portfolio health metrics
- Networking strategy insights

---

Built with ❤️ using Streamlit
