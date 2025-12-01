import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
import plotly.express as px
import plotly.graph_objects as go

def load_and_train_model():
    df = pd.read_csv('student_perfor.csv').drop_duplicates()
    X = df[['Study_Hours_per_Week', 'Attendance_Rate', 'Past_Exam_Scores']]
    y = df['Final_Exam_Score']
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model = LinearRegression()
    model.fit(X_train, y_train)
    return model, df

def predict_score(hours, attendance, past_score, model):
    try:
        import numpy as np
        pred = model.predict(np.array([[hours, attendance, past_score]]))
        return round(float(pred[0]), 1)
    except Exception as e:
        print("Prediction error:", e)
        return "Error"

def generate_plots(df):
    """Generate beautiful, professional dark-themed plots"""
    
    # Color schemes - UPDATED GENDER COLORS
    pass_fail_colors = {'Pass': '#98DEA3', 'Fail': '#FF6B6B'}
    gender_colors = {'Male': '#17A2B8', 'Female': '#FF6B6B'}  # Cyan & Orange for contrast
    education_colors = {
        'High School': '#FF6B6B',
        'Bachelor': '#FDB022', 
        'Master': '#98DEA3',
        'PhD': '#7269E3'
    }
    
    # Plot 1: Study Hours vs Final Score
    fig1 = px.scatter(
        df, 
        x='Study_Hours_per_Week', 
        y='Final_Exam_Score',
        color='Pass_Fail',
        color_discrete_map=pass_fail_colors,
        size='Attendance_Rate',
        hover_data=['Attendance_Rate', 'Past_Exam_Scores', 'Gender'],
        labels={
            'Study_Hours_per_Week': 'Study Hours per Week',
            'Final_Exam_Score': 'Final Exam Score',
            'Pass_Fail': 'Result'
        },
        trendline="ols"
    )
    
    fig1.update_layout(
        title={
            'text': '<b>Study Hours vs Final Score</b>',
            'font': {'size': 16, 'color': 'white', 'family': 'Segoe UI'},
            'x': 0.5,
            'xanchor': 'center'
        },
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(45, 50, 80, 0.3)',
        font={'color': '#b8bcc8', 'size': 11, 'family': 'Segoe UI'},
        xaxis={
            'gridcolor': 'rgba(114, 105, 227, 0.15)',
            'showgrid': True,
            'zeroline': False,
            'title_font': {'size': 13, 'color': '#b8bcc8'}
        },
        yaxis={
            'gridcolor': 'rgba(114, 105, 227, 0.15)',
            'showgrid': True,
            'zeroline': False,
            'title_font': {'size': 13, 'color': '#b8bcc8'}
        },
        hovermode='closest',
        height=450,
        showlegend=True,
        legend={
            'title': {'text': 'Result', 'font': {'size': 12, 'color': 'white'}},
            'bgcolor': 'rgba(39, 44, 57, 0.9)',
            'bordercolor': '#7269E3',
            'borderwidth': 1,
            'font': {'size': 11, 'color': 'white'}
        },
        margin={'l': 60, 'r': 40, 't': 70, 'b': 60}
    )
    
    fig1.update_traces(
        marker={
            'size': 8,
            'line': {'width': 1, 'color': 'rgba(255, 255, 255, 0.2)'},
            'opacity': 0.85
        }
    )
    
    p1 = fig1.to_html(
        full_html=False, 
        include_plotlyjs='cdn',
        config={'displayModeBar': True, 'displaylogo': False}
    )
    
    # Plot 2: Score Distribution by Gender - UPDATED WITH BETTER COLORS
    fig2 = px.histogram(
        df,
        x='Final_Exam_Score',
        color='Gender',
        color_discrete_map=gender_colors,  # Cyan & Orange
        nbins=25,
        labels={'Final_Exam_Score': 'Final Exam Score', 'count': 'Count'},
        barmode='overlay',
        opacity=0.75  # Increased opacity for better visibility
    )
    
    fig2.update_layout(
        title={
            'text': '<b>Score Distribution by Gender</b>',
            'font': {'size': 16, 'color': 'white', 'family': 'Segoe UI'},
            'x': 0.5,
            'xanchor': 'center'
        },
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(45, 50, 80, 0.3)',
        font={'color': '#b8bcc8', 'size': 11, 'family': 'Segoe UI'},
        xaxis={
            'gridcolor': 'rgba(114, 105, 227, 0.15)',
            'showgrid': True,
            'title_font': {'size': 13, 'color': '#b8bcc8'}
        },
        yaxis={
            'gridcolor': 'rgba(114, 105, 227, 0.15)',
            'showgrid': True,
            'title': 'Count',
            'title_font': {'size': 13, 'color': '#b8bcc8'}
        },
        height=450,
        showlegend=True,
        legend={
            'title': {'text': 'Gender', 'font': {'size': 12, 'color': 'white'}},
            'bgcolor': 'rgba(39, 44, 57, 0.9)',
            'bordercolor': '#7269E3',
            'borderwidth': 1,
            'font': {'size': 11, 'color': 'white'}
        },
        margin={'l': 60, 'r': 40, 't': 70, 'b': 60}
    )
    
    # Add border to bars for better distinction
    fig2.update_traces(
        marker={
            'line': {'width': 1.5, 'color': 'rgba(255, 255, 255, 0.3)'}
        }
    )
    
    p2 = fig2.to_html(
        full_html=False, 
        include_plotlyjs='cdn',
        config={'displayModeBar': True, 'displaylogo': False}
    )
    
    # Plot 3: Parental Education Impact - ALL LEVELS
    fig3 = go.Figure()
    
    # Get all unique education levels from data
    education_levels = df['Parental_Education_Level'].unique()
    
    
    for edu_level in education_levels:
        edu_data = df[df['Parental_Education_Level'] == edu_level]['Final_Exam_Score']
        normalized = edu_level.strip().lower()
        color = (
            '#FF6B6B' if normalized == 'high school' else
            '#FDB022' if normalized == 'bachelors' else
            '#98DEA3' if normalized == 'masters' else
            '#7269E3'
        )
        
        # Get color for this education level
        
        
        fig3.add_trace(go.Box(
            y=edu_data,
            name=edu_level,
            marker_color=color,
            boxmean='sd',
            line={'width': 2},
            fillcolor=color,
            opacity=0.7,
            boxpoints='outliers'
        ))
    
    fig3.update_layout(
        title={
            'text': '<b>Parental Education Impact</b>',
            'font': {'size': 16, 'color': 'white', 'family': 'Segoe UI'},
            'x': 0.5,
            'xanchor': 'center'
        },
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(45, 50, 80, 0.3)',
        font={'color': '#b8bcc8', 'size': 11, 'family': 'Segoe UI'},
        xaxis={
            'title': 'Parental Education Level',
            'gridcolor': 'rgba(114, 105, 227, 0.15)',
            'title_font': {'size': 13, 'color': '#b8bcc8'}
        },
        yaxis={
            'title': 'Final Exam Score',
            'gridcolor': 'rgba(114, 105, 227, 0.15)',
            'showgrid': True,
            'title_font': {'size': 13, 'color': '#b8bcc8'}
        },
        showlegend=False,
        height=450,
        margin={'l': 60, 'r': 40, 't': 70, 'b': 60}
    )
    
    p3 = fig3.to_html(
        full_html=False, 
        include_plotlyjs='cdn',
        config={'displayModeBar': True, 'displaylogo': False}
    )
    
    return p1, p2, p3