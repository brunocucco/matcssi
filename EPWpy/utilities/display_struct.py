import numpy as np
import plotly
import plotly.graph_objs as go
import urllib.request as urlreq
from dash import Dash, dcc, html, Input, Output, callback
import dash_bio as dashbio
from dash_bio.utils import xyz_reader


def get_preset_view():   
    preset={
        'resolution': 400,
        'ao': 0.1,
        'outline': 1,
        'atomScale': 0.25,
        'relativeAtomScale': 0.33,
        'bonds': True
        }
    return(preset)

def read_xyz():
    with open('xyz','r') as f:
        data = f.read()#.replace('\n', '')
    return(data)


def display_atoms(atom_pos):

    plotly.offline.init_notebook_mode()

    # Configure the trace.
    trace = go.Scatter3d(
        x=atom_pos[:,0],  # <-- Put your data instead
        y=atom_pos[:,1],  # <-- Put your data instead
        z=atom_pos[:,2],  # <-- Put your data instead
        mode='markers',
        marker={
            'size': 10,
            'opacity': 0.8,
        }
    )

    # Configure the layout.
    layout = go.Layout(
        margin={'l': 0, 'r': 0, 'b': 0, 't': 0}
    )

    data = [trace]

    plot_figure = go.Figure(data=data, layout=layout)

    # Render the plot.
    plotly.offline.iplot(plot_figure)
    #plot_figure.show()

def display_molecule(view={}):#atom_pos):

    plotly.offline.init_notebook_mode()


    app = Dash(__name__)


    data = read_xyz()
    #print(data)
    
    if (len(view) == 0):
        set_view = get_preset_view()
    else:
        set_view = view

    data = xyz_reader.read_xyz(datapath_or_datastring=data, is_datafile=False)

    app.layout = html.Div([
        dcc.Dropdown(
            id='default-speck-preset-views',
            options=[
                {'label': 'Ball and stick', 'value': 'stickball'},
                {'label': 'Default', 'value': 'default'}
           ],
            value='stickball'
        ),
        dashbio.Speck(
        id='default-speck',
        data=data,
        view=set_view
        #presetView = 'stickball'
        ),
        ])
    #print(data)

    #app.run(debug=True)
    #app.run(jupyter_mode="external",port=1234)
    return(app)

@callback(
        Output('default-speck', 'presetView'),
        Input('default-speck-preset-views', 'value')
)

def update_preset_view(preset_name):
    return preset_name


if __name__ == '__main__':
    #app = Dash(__name__)
    draw_molecule()

    #app.run(debug=True)



#if __name__=="__main__":

 #   display_atoms()
