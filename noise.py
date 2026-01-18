#!/usr/bin/env -S python3

"""
@author Connor Walstrom (walst110@umn.edu)
@brief Add random noise to a file
@version 1.0.0
@date 01-17-2026
@copyright CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/)
"""

import typing
import secrets

import os
import sys
import argparse

ParserArg = list[int | str, ...] | None

def _validate_args(arg: ParserArg, exlen: int, elenmsg: str, enegmsg: str = "") -> None:
	"""Validate argparse arguments

	Args:
		arg (ParserArg): One of the arguments returned from running argparse.ArgumentParser().parse_args()
		exlen (int): The expected length of the array
		elenmsg (str): An error message to emit if array lengths do not match
		enegmsg (str, optional): An error message to emit if the array is numerical, and one of the numbers is negative. Defaults to "".
	"""
	if not arg is None:
		# Check that expected length and real length are equal
		if (len(arg) != exlen) and not len(arg) <= 1:
			print("Error: " + elenmsg, file=sys.stderr)
			exit(1)

		# Check that, if the argument takes a numerical input, none of the entries are negative
		if isinstance(arg[0], int):
			for e in arg:
				if e < 0:
					print("Error: " + enegmsg, file=sys.stderr)
					exit(1)

	return

def _not_imp_warning(cond: bool, warnmsg: str) -> None:
	"""Emits a warning to the user explaining an unimplemented feature. Asks user to explicitly agree to running the program in spite of the unimplemented feature

	Args:
		cond (bool): Whether to emit the warning or not
		warnmsg (str): The warning to emit
	"""
	if cond:
		answer: str = input("Warning: " + warnmsg + ". Do you want to continue? [y/N]: ")
		if len(answer) < 1 or (answer[0] != 'y' and answer[0] != 'Y'):
			exit(0)

	return

def _seek_wrapper(file: typing.IO, pos: int, whence: int = 0) -> int:
	"""A wrapper for the seek() function to support fs entities that don't support seeking

	Args:
		file (typing.IO): A file object
		pos (int): The position to seek to
		whence (int, optional): Which position to seek from. Defaults to os.SEEK_SET (0).

	Returns:
		int: The position of the file pointer

	Warning:
		This is not a 1:1 reimplementation of seek, and may cause issues on files that don't support seeking. Beware!
	"""
	res: int = 0
	if file.seekable():
		res = file.seek(pos, whence)
	else:
		res = len(file.read(pos))
		# This is not a 1:1 recreation of seek. Beware!

	return res

def getFileSize(file: typing.IO) -> int:
	"""Get the size of a file using seek

	Args:
		file (typing.IO): A seekable file to size

	Returns:
		int: The length of the file. -1 on error / unseekable file
	"""
	res: int = -1
	if not file.seekable():
		return res

	file.seek(0, os.SEEK_END)
	res = file.tell()
	file.seek(0, os.SEEK_SET)

	return res

if __name__ == "__main__":
	parser: argparse.ArgumentParser = argparse.ArgumentParser(
		prog="noiser",
		description="programatically add random noise to a file",
#		epilog=""
	)
	parser.add_argument("-f", "--files", 		nargs="+",				help="files to noise", type=str, required=True)
	parser.add_argument("-O", "--offset", 		nargs="+",				help="number of bytes from file start to skip. If single argument specified, all files skip that many bytes. If multiple are specified, each file skips bytes in order", type=int)
	parser.add_argument("-l", "--length", 		nargs="+",				help="number of noise bytes to write at a time. If single argument specified, all files write that many bytes. If multiple are specified, each file writes bytes in order", type=int)
	parser.add_argument("-rl", "--randlen",		action="store_true",	help="flag option. Requires -l or --length to be specified. Changes length behavior from always inserting length bytes to inserting between 0 and length bytes")
	parser.add_argument("-r", "--brange", 		nargs="+",				help="specifies the range of bytes from zero to the specified number that should be skipped before adding more noise", type=int)
	parser.add_argument("-nc", "--noclobber",	action="store_true",	help="insert new bytes instead of clobbering already existing bytes")
	parser.add_argument("-o", "--output", 		nargs="+",				help="file to output to. If a single output is specified, all files write to that output. If multiple are, each file writes to its respective output", type=str)
	parser.add_argument("-e", "--ext", 			nargs=1,				help="extension to append to noised files", type=str)

	args: argparse.Namespace = parser.parse_args()
	_validate_args(args.offset, len(args.files), "File and offset counts do not match", "A given offset is negative")
	_validate_args(args.length, len(args.files), "File and length counts do not match", "A given length is negative")
	_validate_args(args.brange, len(args.files), "File and range counts do not match", "A given range is negative")
	_validate_args(args.output, len(args.files), "File and output counts do not match")

	if (args.output is not None) and (args.ext is not None):
		print("Error: Both output and extension arguments specified when they are mutually exclusive")
		exit(1)

	if args.randlen and args.length is None:
		print("Error: randlen flag enabled without specifying a length", file=sys.stdout)
		exit(1)

	_not_imp_warning(not args.output is None, "The output setting has not actually been implemented yet (files will be edited in-place)")
	_not_imp_warning(args.noclobber, "The no clobber setting has not actually been implemented yet (adding noise will overwrite existing data)")


	# Now deal with the arguments

	for i, name in enumerate(args.files):
		offset: int = 0 if args.offset is None else args.offset[i % len(args.offset)]
		length: int = 0 if args.length is None else args.length[i % len(args.length)]
		brange: int = 0 if args.brange is None else args.brange[i % len(args.brange)]
		output: str = name if args.output is None else args.output[i % len(args.output)]
			# This may be the greatest hack of all time

		try:
			with open(name, mode="rb+") as cur_file:
				_seek_wrapper(cur_file, offset, os.SEEK_SET)

				totalWritten: int = 0
				initialSize: int = getFileSize(cur_file)

				while totalWritten < initialSize:
					_seek_wrapper(cur_file, secrets.randbelow(brange + 1), os.SEEK_CUR)
					totalWritten += cur_file.write(
						secrets.token_bytes(secrets.randbelow(length + 1)) if args.randlen
						else secrets.token_bytes(length)
					)

		except Exception as e:
			print(f"Error: Could not noise file \"{name}\", skipping...\n\t> Reason: {e}", file=sys.stderr)
			continue

	exit(0)

# TODO: Make sure that the writer only ever writes as many bytes as the original file has. Currently it can overshoot