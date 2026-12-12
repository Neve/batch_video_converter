#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
  Version 0.0.1
  A script to rename movie files using defined pattern
  
  Usage:
  Run  - targeting the mkv file or mkv dir

"""
import os




def rename_files(file_list):
    """
    Renames a list of movie files by processing their file paths.
    This function takes a list of file paths, extracts the file names, and prints
    debug information about the original file name, the full file name with extension,
    and the file name without extension.
    Args:
      file_list (list of str): A list of file paths to be processed.
    Returns:
      None: This function does not return any value. It only prints debug information.
    """
    for movie_file_path in file_list:
        print(f" original name is {movie_file_path} \n")
        movie_filename_full = os.path.basename(movie_file_path) # movie_file.2004.mp4
        movie_filename = os.path.splitext(movie_filename_full)[0]
        print(f"  DEBUG: The mp4 file full :\n    {movie_filename_full}")
        print(f"  DEBUG: The mp4 file name:\n    {movie_filename}")



    # white_spacing = movie_filename.replace('.',' ')
    # print(f"  DEBUG: The mp4 file name:\n    {white_spacing}")

# The main part
def main():
    """
    Main function to handle the renaming of movie files in a specified directory.

    Raises:
      IndexError: If the script is invoked without the required arguments.
      Exception: If any error occurs during the renaming process.
    """
    #TODO: Implement the main logic https://ai.google.dev/gemini-api/docs/text-generation 

if __name__ == '__main__':
    main()
    