"""Execute the existing notebooks in separate fresh Jupyter kernels."""
import argparse
import os
from pathlib import Path
import sys
import tempfile
import nbformat
from nbclient import NotebookClient
from jupyter_client import KernelManager

ROOT=Path(__file__).resolve().parents[1]


class ReportingClient(NotebookClient):
    def process_message(self,msg,cell,cell_index):
        if msg['msg_type']=='stream':
            print(msg['content']['text'],end='',flush=True)
        return super().process_message(msg,cell,cell_index)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--no-save',action='store_true',help='Execute in memory, preserving source notebooks and their saved outputs.')
    parser.add_argument('--working-directory',default='.',help='Project-relative kernel working directory; defaults to the project root.')
    parser.add_argument('notebooks',nargs='*',default=['model/baseline/Synthetic_Data_Tomato.ipynb','model/validation/Chat_Tomato_Validation.ipynb'])
    args=parser.parse_args()
    working_directory=(ROOT/args.working_directory).resolve()
    if not working_directory.is_relative_to(ROOT) or not working_directory.is_dir():
        raise ValueError('Working directory must be an existing folder inside this project.')
    os.chdir(ROOT)
    for variable,directory in [('IPYTHONDIR','tmp/ipython'),('JUPYTER_RUNTIME_DIR','tmp/jupyter'),
                               ('MPLCONFIGDIR','tmp/matplotlib'),('TEMP','tmp/notebook_runtime'),
                               ('TMP','tmp/notebook_runtime'),('JUPYTER_CONFIG_DIR','tmp/jupyter_config'),
                               ('JUPYTER_DATA_DIR','tmp/jupyter_data')]:
        folder=ROOT/directory; folder.mkdir(parents=True,exist_ok=True)
        os.environ[variable]=str(folder)
    tempfile.tempdir=os.environ['TEMP']
    os.environ['MPLBACKEND']='module://matplotlib_inline.backend_inline'
    for filename in args.notebooks:
        path=(ROOT/filename).resolve()
        if not path.is_relative_to(ROOT) or path.suffix.lower()!='.ipynb':
            raise ValueError('Notebook execution/save path must be an .ipynb inside this project.')
        notebook=nbformat.read(path,as_version=4)
        for cell in notebook.cells:
            if cell.cell_type=='code': cell.outputs=[];cell.execution_count=None
        kernel=KernelManager(kernel_name='python3')
        kernel.kernel_spec.argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}']
        client=ReportingClient(notebook,km=kernel,timeout=7200,resources={'metadata':{'path':str(working_directory)}})
        def started(cell,cell_index,**kwargs):
            if cell.cell_type=='code': print(f'{filename}: cell {cell_index+1}/{len(notebook.cells)}',flush=True)
        client.on_cell_start=started
        def completed(cell, cell_index, **kwargs):
            if cell.cell_type == 'code' and not args.no_save:
                nbformat.write(notebook, path)
        client.on_cell_executed=completed
        try:
            client.execute()
        finally:
            if not args.no_save:
                nbformat.write(notebook,path)
            if client.kc is not None:
                client.kc.stop_channels()
            if kernel.has_kernel:
                kernel.shutdown_kernel(now=True)
        # Keep the final actual Markdown cell synchronized with computed evidence.
        for cell in reversed(notebook.cells):
            if cell.cell_type=='code':
                summaries=[o['data']['text/markdown'] for o in cell.outputs if 'text/markdown' in o.get('data',{})]
                if summaries and notebook.cells[-1].cell_type=='markdown':
                    notebook.cells[-1].source=summaries[-1]
                break
        notebook.metadata['execution_method']='nbclient; fresh Jupyter kernel using project interpreter'
        nbformat.validate(notebook)
        if not args.no_save:
            nbformat.write(notebook,path)
        action='executed in memory; source notebook preserved' if args.no_save else f'executed and saved ({path.stat().st_size:,} bytes)'
        print(f'PASS: {filename} {action}.',flush=True)


if __name__=='__main__': main()
