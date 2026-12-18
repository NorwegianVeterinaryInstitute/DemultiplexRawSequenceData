'''
This is a file with all the constant-constants: things that should be parametrized but they will never change

use by

from demux.config import constants
'''

import re

# directory names
DATA_ROOT_DIR:str           = "/data"
RAW_DATA_DIR_NAME:str       = "rawdata"
DEMULTIPLEX_DIR_NAME:str    = "demultiplex"
FOR_TRANSFER_DIR_NAME:str   = "for_transfer"
SAMPLESHEET_DIR_NAME:str    = "samplesheets"
LOG_DIR_NAME:str            = "log"
MULTIQC_DATA_DIR_NAME:str   = "multiqc_data"

# suffixes
CSV_SUFFIX:str              = ".csv"
QC_SUFFIX:str               = "_qc"
DEMULTIPLEX_DIR_SUFFIX:str  = "_demultiplex"
ZIP_SUFFIX:str              = '.zip'
GZ_SUFFIX:str               = ".gz"
COMPRESSED_FASTQ_SUFFIX:str = '.fastq.gz' 
TAR_SUFFIX:str              = '.tar'

MD5_SUFFIX:str              = ".md5"
MD5_LENGTH:int              = 16  # 128 bits
SHA512_SUFFIX:str           = ".sha512"
SHA512_LENGTH:int           = 64  # 512 bits

NIRD_MODE_SSH:str           = "ssh"
NIRD_MODE_SSH_2FA:str       = "ssh2fa"
NIRD_MODE_MOUNTED:str       = "mounted"

SERIAL_COPYING:str          = "serial"
PARALLEL_COPYING:str        = "parallel"

BITWARDEN_CLI_PATH:str      = "/usr/local/bin/bw"
# CURL_CLI_PATH:str           = "/usr/bin/curl" # we do not need curl, we are making the API calls using urllib of python

READ_ONLY_BINARY:str        = "rb"
READ_ONLY_TEXT:str          = "r"
WRITE_ONLY_BINARY:str       = "wb"
HASH_CHUNK_SIZE:int         = 65536  # 64 KiB

CRLF:bytes                  = b'\r\n'

USER_SSH_CONFIG_PATH: str       = "~/.ssh/config"
USER_SSH_KNOWN_HOSTS_PATH: str  = "~/.ssh/known_hosts"

BW_IP                           = '127.0.0.1'
BW_BASE_URL: str                = f'http://{BW_IP}'
BW_PORT:int                     = 8087
BW_PASSPHRASE_ITEM_SUFFIX: str  = " ssh passphrase"       # Bitwarden item name: "<hostname> ssh passphrase", password field holds the key passphrase

SSH_AUTH_KEY: str               = "key"
SSH_AUTH_2FA: str               = "2fa"
SSH_AUTH_PASSWORD: str          = "password"

RUNID_PATTERN                   = re.compile(r'^\d{6}_[A-Z0-9]+_\d{4}_(\d{9}-[A-Z0-9]{5}|[AB][A-Z0-9]{9})$') # make sure that the RunID we get passed follows a pattern

MISEQ_TAGS                      = ['M06578', 'M09180', 'SH01853']  # array of serial numbers for miseq. Add serial when we buy or retire a machine, so we canvalidate the run is from our machines.
NEXTSEQ_TAGS                    = ['NB552450']                     # array of serial numbers for nextseq. Add serial when we buy or retire a machine, so we canvalidate the run is from our machines.

VERSION                         = '2.0'

IRIDA_TIMEOUT_MULTIPLIER:int          = 10
IRIDA_RATE_LIMIT_DELAY:float          = 0.5

# IRIDA sample name validation regex is ^[^\.]*$ but the error message lists more forbidden characters:
# ? ( ) [ ] / = + < > : ; " ' , * ^ | & .
IRIDA_FORBIDDEN_SAMPLE_NAME_CHARS:str = '.?()[]/ =+<>:;"\',*^|&'



HTTP_GET:str                    = "GET"
HTTP_POST:str                   = "POST"
HTTP_PATCH:str                  = "PATCH"
HTTP_DELETE:str                 = "DELETE"

HTTP_HEADER_AUTHORIZATION:str   = "Authorization"
HTTP_HEADER_ACCEPT:str          = "Accept"
HTTP_HEADER_CONTENT_TYPE:str    = "Content-Type"
HTTP_CONTENT_TYPE_JSON:str      = "application/json"
HTTP_CONTENT_TYPE_GZIP:str      = "application/gzip"
HTTP_BEARER_PREFIX:str          = "Bearer"
HTTP_TRANSIENT_STATUS_CODES:tuple[ int, ... ] = ( 502, 503, 504 )     # gateway and overload answers from Tomcat or the proxy; worth a retry
