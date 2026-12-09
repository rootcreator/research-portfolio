import { createClient } from './client'

/**
 * Uploads a file to a Supabase storage bucket.
 * @param bucket The name of the Supabase storage bucket.
 * @param path The destination path inside the bucket (e.g. 'avatars/user-1.png').
 * @param file The file object to upload.
 */
export async function uploadFile(bucket: string, path: string, file: File) {
  const supabase = createClient()
  const { data, error } = await supabase.storage
    .from(bucket)
    .upload(path, file, {
      cacheControl: '3600',
      upsert: true,
    })

  if (error) {
    throw error
  }
  return data
}

/**
 * Gets the public URL of a file in a Supabase storage bucket.
 * @param bucket The name of the Supabase storage bucket.
 * @param path The path of the file inside the bucket.
 */
export function getFileUrl(bucket: string, path: string) {
  const supabase = createClient()
  const { data } = supabase.storage.from(bucket).getPublicUrl(path)
  return data.publicUrl
}

/**
 * Deletes a file from a Supabase storage bucket.
 * @param bucket The name of the Supabase storage bucket.
 * @param path The path of the file to delete.
 */
export async function deleteFile(bucket: string, path: string) {
  const supabase = createClient()
  const { data, error } = await supabase.storage.from(bucket).remove([path])

  if (error) {
    throw error
  }
  return data
}

/**
 * Lists files in a Supabase storage bucket directory.
 * @param bucket The name of the Supabase storage bucket.
 * @param path The directory path to list.
 */
export async function listFiles(bucket: string, path?: string) {
  const supabase = createClient()
  const { data, error } = await supabase.storage
    .from(bucket)
    .list(path || '', {
      limit: 100,
      offset: 0,
      sortBy: { column: 'name', order: 'asc' },
    })

  if (error) {
    throw error
  }
  return data
}
