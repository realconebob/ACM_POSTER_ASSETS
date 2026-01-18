#!/usr/bin/python3

import typing

import os
import sys
import argparse

ParserArg = list[int | str, ...] | None

def _validate_args(arg: ParserArg, exlen: int, elenmsg: str, enegmsg: str = "") -> None:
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
	if cond:
		answer: str = input("Warning: " + warnmsg + ". Do you want to continue? [y/N]: ")
		if len(answer) < 1 or (answer[0] != 'y' and answer[0] != 'Y'):
			exit(0)

	return

if __name__ == "__main__":
	parser: argparse.ArgumentParser = argparse.ArgumentParser(
		prog="noiser",
		description="programatically add random noise to a file",
#		epilog=""
	)
	parser.add_argument("-f", "--files", 		nargs="+",				help="files to noise", type=str, required=True)
	parser.add_argument("-O", "--offset", 		nargs="+",				help="number of bytes from file start to skip. If single argument specified, all files skip that many bytes. If multiple are specified, each file skips bytes in order", type=int)
	parser.add_argument("-l", "--length", 		nargs="+",				help="number of noise bytes to write at a time. If single argument specified, all files write that many bytes. If multiple are specified, each file writes bytes in order", type=int)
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
			with open(name, mode="r+") as cur_file:
				if(cur_file.seekable()):
					cur_file.seek(offset, os.SEEK_SET)
				else:
					cur_file.read(offset)

				# print(cur_file.read())
				# Use a good rng to:
					# 1 - Seek a random amount in the range
					# 2 - Generate `length` random bytes and write them to the specified output

		except Exception as e:
			print(f"Error: Could not write to file \"{name}\", skipping...\n\t> Reason: {e}", file=sys.stderr)
			continue

	exit(0)
