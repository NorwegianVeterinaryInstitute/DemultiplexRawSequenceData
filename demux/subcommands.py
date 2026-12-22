# demux/subcommands.py

"""
One handler per subcommand.
`run` and scan mode (no subcommand) go through main( ) in demultiplex.py; every other subcommand lands here.
Each handler is a stub until the subcommand is implemented: it stops the script with "not yet implemented".
"""

import argparse
import os
import pathlib
import stat

from demux.config import constants
from demux.core import demux
from demux.util.lock import setup_lock
from demux.util.logging import setup_logging


def _not_implemented( args: argparse.Namespace ) -> None:
    """
    Stop the script: the subcommand exists on the command line but has no implementation yet.
    """
    raise SystemExit( f"error: {args.subcommand}: not yet implemented." )


def subcommand_validate( args: argparse.Namespace ) -> None:
    """
    validate: not yet implemented.
    """
    _not_implemented( args )


def subcommand_clean( args: argparse.Namespace ) -> None:
    """
    clean: not yet implemented.
    """
    _not_implemented( args )


def subcommand_delete( args: argparse.Namespace ) -> None:
    """
    delete: not yet implemented.
    """
    _not_implemented( args )


def subcommand_rename_run( args: argparse.Namespace ) -> None:
    """
    rename-run: not yet implemented.
    """
    _not_implemented( args )


def subcommand_rename_sample( args: argparse.Namespace ) -> None:
    """
    rename-sample: not yet implemented.
    """
    _not_implemented( args )


def subcommand_export_rawdata( args: argparse.Namespace ) -> None:
    """
    export-rawdata: not yet implemented.
    """
    _not_implemented( args )


def subcommand_archive( args: argparse.Namespace ) -> None:
    """
    archive: not yet implemented.
    """
    _not_implemented( args )


def subcommand_tag( args: argparse.Namespace ) -> None:
    """
    tag: --complete writes the completion markers for a delivery done by hand (#248).
    --badrun and --control are not yet implemented.
    """
    if args.badrun or args.control:
        _not_implemented( args )
    _tag_complete( args.RunID[ 0 ], args.complete )


# --complete target -> marker file(s) it writes
_COMPLETE_MARKERS: dict = {
    'demux':  [ demux.demultiplexCompleteFile ],
    'vigasp': [ demux.vigaspDeliveryCompleteFile ],
    'nird':   [ demux.nirdDeliveryCompleteFile ],
    'all':    [ demux.demultiplexCompleteFile, demux.vigaspDeliveryCompleteFile, demux.nirdDeliveryCompleteFile ],
}


def _tag_complete( RunID: str, target: str ) -> None:
    """
    Touch the completion marker(s) for {target} in /data/demultiplex/{RunID}_demultiplex.
    When all three delivery markers are present afterwards, touch RunComplete.txt and delete
    DemultiplexFailed.txt so the scanner releases the queue on the next tick.
    A marker that already exists is left alone. No check is made against NIRD or IRIDA:
    the operator asserts the delivery happened.
    Takes the demux lock first, so the markers never land while a run is in progress.
    """
    setup_logging( )
    setup_lock( )

    run_dir = os.path.join( demux.demultiplexDir, RunID + constants.DEMULTIPLEX_DIR_SUFFIX )
    if not os.path.isdir( run_dir ):
        raise SystemExit( f"error: {run_dir} does not exist." )

    mode = stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH
    for marker in _COMPLETE_MARKERS[ target ]:
        path = os.path.join( run_dir, marker )
        if os.path.exists( path ):
            print( f"{RunID}: {marker} already there" )
            continue
        pathlib.Path( path ).touch( mode = mode, exist_ok = True )
        print( f"{RunID}: wrote {marker}" )

    delivered = all( os.path.exists( os.path.join( run_dir, marker ) ) for marker in _COMPLETE_MARKERS[ 'all' ] )
    if not delivered:
        print( f"{RunID}: not all delivery markers present, run stays incomplete" )
        raise SystemExit( 0 )

    run_complete = os.path.join( run_dir, demux.runCompleteFile )
    if not os.path.exists( run_complete ):
        pathlib.Path( run_complete ).touch( mode = mode, exist_ok = True )
        print( f"{RunID}: wrote {demux.runCompleteFile}" )

    failed = os.path.join( run_dir, demux.demultiplexFailedFile )
    if os.path.exists( failed ):
        os.remove( failed )
        print( f"{RunID}: deleted {demux.demultiplexFailedFile}" )

    print( f"{RunID}: run complete" )
    raise SystemExit( 0 )


def subcommand_list( args: argparse.Namespace ) -> None:
    """
    list: not yet implemented.
    """
    _not_implemented( args )


def subcommand_status( args: argparse.Namespace ) -> None:
    """
    status: not yet implemented.
    """
    _not_implemented( args )


def subcommand_statistics( args: argparse.Namespace ) -> None:
    """
    statistics: not yet implemented.
    """
    _not_implemented( args )


def subcommand_notify( args: argparse.Namespace ) -> None:
    """
    notify: not yet implemented.
    """
    _not_implemented( args )


def subcommand_approve( args: argparse.Namespace ) -> None:
    """
    approve: not yet implemented.
    """
    _not_implemented( args )


def subcommand_reject( args: argparse.Namespace ) -> None:
    """
    reject: not yet implemented.
    """
    _not_implemented( args )


def subcommand_daemon( args: argparse.Namespace ) -> None:
    """
    daemon: not yet implemented.
    """
    _not_implemented( args )


# subcommand name, as argparse sets args.subcommand -> handler
SUBCOMMAND_HANDLERS: dict = {
    'validate':       subcommand_validate,
    'clean':          subcommand_clean,
    'delete':         subcommand_delete,
    'rename-run':     subcommand_rename_run,
    'rename-sample':  subcommand_rename_sample,
    'export-rawdata': subcommand_export_rawdata,
    'archive':        subcommand_archive,
    'tag':            subcommand_tag,
    'list':           subcommand_list,
    'status':         subcommand_status,
    'statistics':     subcommand_statistics,
    'notify':         subcommand_notify,
    'approve':        subcommand_approve,
    'reject':         subcommand_reject,
    'daemon':         subcommand_daemon,
}
